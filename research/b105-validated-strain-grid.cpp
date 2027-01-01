#include <algorithm>
#include <array>
#include <cfenv>
#include <chrono>
#include <cmath>
#include <csignal>
#include <cstddef>
#include <cstdint>
#include <cstdlib>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <string>
#include <sys/resource.h>
#include <unistd.h>

#include <omp.h>

namespace {

constexpr int grid_size = 4096;
constexpr int grid_mask = grid_size - 1;
constexpr int workers = 32;
constexpr std::int64_t trig_scale = 1LL << 62;
constexpr std::int64_t coefficient_scale = 1LL << 24;
constexpr int combined_scale_exponent = 86;
constexpr int sylvester_scale_exponent = 34;
constexpr int normalized_scale_exponent = combined_scale_exponent + sylvester_scale_exponent;
constexpr std::int64_t root_cosine_low = 4611680592556051597LL;
constexpr std::int64_t root_cosine_high = 4611680592556051598LL;
constexpr std::int64_t root_sine_low = 7074234977634093LL;
constexpr std::int64_t root_sine_high = 7074234977634094LL;
constexpr std::int64_t certified_cap = 5897600840LL;
constexpr std::int64_t midpoint_threshold = certified_cap - 1;
constexpr std::int64_t mutated_cap = certified_cap - 6;
constexpr std::uint64_t address_space_cap = 24ULL << 30U;
constexpr unsigned int wall_cap_seconds = 1800;

__extension__ using SignedWide = __int128;
__extension__ using UnsignedWide = unsigned __int128;

struct Interval {
    std::int64_t low;
    std::int64_t high;
};

struct PairTerm {
    int a;
    int b;
    int kind;
    std::array<std::int64_t, 5> coefficients;
};

struct Minors {
    long double first;
    long double second;
    long double third;
    long double maximum_absolute_entry;
};

struct ScanResult {
    long double minimum_first;
    long double minimum_second;
    long double minimum_third;
    long double maximum_absolute_entry;
    int minimum_third_row;
    int minimum_third_column;
    bool mutation_rejected;
    bool grid_value_mutation_rejected;
    double elapsed_seconds;
    long maximum_rss_kib;
};

constexpr std::array<PairTerm, 20> pair_terms{{
    {26, 377, 0, {0LL, 0LL, -11795053936640LL, 0LL, -94360431493120LL}},
    {52, 754, 0, {0LL, 0LL, -5242246194062LL, 0LL, -41937969552498LL}},
    {-73, 129, 1, {14635355650272LL, 2278567147964LL, 0LL, -14635355650272LL, 0LL}},
    {-117, 91, 1, {11923286273006LL, -8787533653402LL, 0LL, -11923286273006LL, 0LL}},
    {-147, -19, 1, {29638832689250304LL, 39518443585667072LL, 0LL, -29638832689250304LL, 0LL}},
    {-129, 73, 1, {-29638921559257153LL, 39518562079009537LL, 0LL, 29638921559257153LL, 0LL}},
    {-143, 39, 1, {2156017917630LL, -14653910399501LL, 0LL, -2156017917630LL, 0LL}},
    {-121, 358, 1, {0LL, 0LL, -20641344389120LL, 0LL, -36122352680960LL}},
    {-146, 258, 1, {6504602511232LL, 1012696510206LL, 0LL, -6504602511232LL, 0LL}},
    {-234, 182, 1, {5299238343558LL, -3905570512623LL, 0LL, -5299238343558LL, 0LL}},
    {-294, -38, 1, {13172814528555691LL, 17563752704740921LL, 0LL, -13172814528555691LL, 0LL}},
    {-258, 146, 1, {-13172854026336512LL, 17563805368448683LL, 0LL, 13172854026336512LL, 0LL}},
    {-286, 78, 1, {958230185613LL, -6512849066445LL, 0LL, -958230185613LL, 0LL}},
    {-286, 247, 1, {0LL, 0LL, -25801680486400LL, 0LL, -14743817420800LL}},
    {-377, 26, 1, {0LL, 0LL, -206413443891200LL, 0LL, 25801680486400LL}},
    {-359, 118, 1, {0LL, 0LL, -206413443891200LL, 0LL, -25801680486400LL}},
    {-242, 716, 1, {0LL, 0LL, -9173930839609LL, 0LL, -16054378969316LL}},
    {-572, 494, 1, {0LL, 0LL, -11467413549511LL, 0LL, -6552807742578LL}},
    {-754, 52, 1, {0LL, 0LL, -91739308396089LL, 0LL, 11467413549511LL}},
    {-718, 236, 1, {0LL, 0LL, -91739308396089LL, 0LL, -11467413549511LL}},
}};

std::int64_t floor_divide_scale(SignedWide value) {
    SignedWide quotient = value / trig_scale;
    const SignedWide remainder = value % trig_scale;
    if (remainder < 0) {
        --quotient;
    }
    if (
        quotient < std::numeric_limits<std::int64_t>::min() ||
        quotient > std::numeric_limits<std::int64_t>::max()
    ) {
        throw std::runtime_error("fixed-point interval quotient overflowed int64");
    }
    return static_cast<std::int64_t>(quotient);
}

std::int64_t ceil_divide_scale(SignedWide value) {
    return -floor_divide_scale(-value);
}

Interval multiply_interval(const Interval& left, const Interval& right) {
    const std::array<SignedWide, 4> products{{
        static_cast<SignedWide>(left.low) * right.low,
        static_cast<SignedWide>(left.low) * right.high,
        static_cast<SignedWide>(left.high) * right.low,
        static_cast<SignedWide>(left.high) * right.high,
    }};
    const auto [minimum, maximum] = std::minmax_element(products.begin(), products.end());
    return {floor_divide_scale(*minimum), ceil_divide_scale(*maximum)};
}

Interval add_interval(const Interval& left, const Interval& right) {
    return {left.low + right.low, left.high + right.high};
}

Interval subtract_interval(const Interval& left, const Interval& right) {
    return {left.low - right.high, left.high - right.low};
}

std::uint64_t fnv_byte(std::uint64_t digest, std::uint8_t value) {
    digest ^= value;
    return digest * 1099511628211ULL;
}

std::uint64_t fnv_u64(std::uint64_t digest, std::uint64_t value) {
    for (unsigned int shift = 0; shift < 64; shift += 8) {
        digest = fnv_byte(digest, static_cast<std::uint8_t>((value >> shift) & 0xffU));
    }
    return digest;
}

std::uint64_t coefficient_digest(const std::array<PairTerm, 20>& terms) {
    std::uint64_t digest = 1469598103934665603ULL;
    for (const PairTerm& term : terms) {
        digest = fnv_u64(digest, static_cast<std::uint64_t>(static_cast<std::int64_t>(term.a)));
        digest = fnv_u64(digest, static_cast<std::uint64_t>(static_cast<std::int64_t>(term.b)));
        digest = fnv_u64(digest, static_cast<std::uint64_t>(term.kind));
        for (const std::int64_t coefficient : term.coefficients) {
            digest = fnv_u64(digest, static_cast<std::uint64_t>(coefficient));
        }
    }
    return digest;
}

std::uint64_t trig_digest(
    const std::array<std::int64_t, grid_size>& cosine,
    const std::array<std::int64_t, grid_size>& sine
) {
    std::uint64_t digest = 1469598103934665603ULL;
    for (int index = 0; index < grid_size; ++index) {
        digest = fnv_u64(digest, static_cast<std::uint64_t>(cosine[static_cast<std::size_t>(index)]));
        digest = fnv_u64(digest, static_cast<std::uint64_t>(sine[static_cast<std::size_t>(index)]));
    }
    return digest;
}

std::int64_t midpoint(const Interval& value) {
    return value.low + (value.high - value.low) / 2;
}

std::int64_t radius(const Interval& value) {
    return (value.high - value.low + 1) / 2;
}

void build_trig_table(
    std::array<std::int64_t, grid_size>& cosine,
    std::array<std::int64_t, grid_size>& sine,
    std::int64_t& maximum_radius,
    Interval& terminal_cosine,
    Interval& terminal_sine
) {
    const Interval root_cosine{root_cosine_low, root_cosine_high};
    const Interval root_sine{root_sine_low, root_sine_high};
    Interval current_cosine{trig_scale, trig_scale};
    Interval current_sine{0, 0};
    maximum_radius = 0;
    for (int index = 0; index < grid_size; ++index) {
        cosine[static_cast<std::size_t>(index)] = midpoint(current_cosine);
        sine[static_cast<std::size_t>(index)] = midpoint(current_sine);
        maximum_radius = std::max(
            {maximum_radius, radius(current_cosine), radius(current_sine)}
        );
        const Interval next_cosine = subtract_interval(
            multiply_interval(current_cosine, root_cosine),
            multiply_interval(current_sine, root_sine)
        );
        const Interval next_sine = add_interval(
            multiply_interval(current_sine, root_cosine),
            multiply_interval(current_cosine, root_sine)
        );
        current_cosine = next_cosine;
        current_sine = next_sine;
    }
    terminal_cosine = current_cosine;
    terminal_sine = current_sine;
    maximum_radius = std::max(
        {maximum_radius, radius(terminal_cosine), radius(terminal_sine)}
    );
    if (
        terminal_cosine.low > trig_scale || terminal_cosine.high < trig_scale ||
        terminal_sine.low > 0 || terminal_sine.high < 0
    ) {
        throw std::runtime_error("4096-step root interval failed to enclose unity");
    }
}

std::array<SignedWide, 5> strain_midpoint_numerators(
    int row,
    int column,
    const std::array<std::int64_t, grid_size>& cosine,
    const std::array<std::int64_t, grid_size>& sine
) {
    std::array<SignedWide, 5> sums{};
    for (const PairTerm& term : pair_terms) {
        const int phase = (term.a * row + term.b * column) & grid_mask;
        const std::int64_t trigonometric = term.kind == 0
            ? cosine[static_cast<std::size_t>(phase)]
            : sine[static_cast<std::size_t>(phase)];
        for (std::size_t component = 0; component < sums.size(); ++component) {
            sums[component] +=
                static_cast<SignedWide>(term.coefficients[component]) * trigonometric;
        }
    }
    return sums;
}

long double normalized_integer(SignedWide value) {
    const bool negative = value < 0;
    const UnsignedWide magnitude = negative
        ? static_cast<UnsignedWide>(-value)
        : static_cast<UnsignedWide>(value);
    const std::uint64_t high = static_cast<std::uint64_t>(magnitude >> 64U);
    const std::uint64_t low = static_cast<std::uint64_t>(magnitude);
    long double converted = std::ldexp(static_cast<long double>(high), 64);
    converted += static_cast<long double>(low);
    converted = std::ldexp(converted, -normalized_scale_exponent);
    return negative ? -converted : converted;
}

Minors leading_minors(
    const std::array<SignedWide, 5>& strain,
    std::int64_t threshold
) {
    const SignedWide diagonal = static_cast<SignedWide>(threshold) << combined_scale_exponent;
    const long double b00 = normalized_integer(diagonal - strain[0]);
    const long double b01 = normalized_integer(-strain[1]);
    const long double b02 = normalized_integer(-strain[2]);
    const long double b11 = normalized_integer(diagonal - strain[3]);
    const long double b12 = normalized_integer(-strain[4]);
    const long double b22 = normalized_integer(diagonal);

    const long double product00_11 = b00 * b11;
    const long double product01_01 = b01 * b01;
    const long double second = product00_11 - product01_01;

    const long double positive0 = product00_11 * b22;
    const long double positive1 = (2 * b01 * b02) * b12;
    const long double negative0 = (b00 * b12) * b12;
    const long double negative1 = (b11 * b02) * b02;
    const long double negative2 = (b22 * b01) * b01;
    long double third = positive0 + positive1;
    third -= negative0;
    third -= negative1;
    third -= negative2;

    const long double maximum_absolute_entry = std::max(
        {std::abs(b00), std::abs(b01), std::abs(b02), std::abs(b11),
         std::abs(b12), std::abs(b22)}
    );
    return {b00, second, third, maximum_absolute_entry};
}

bool sylvester_passes(const Minors& minors) {
    const long double unit_roundoff = std::ldexp(1.0L, -64);
    const long double first_envelope = 2 * unit_roundoff;
    const long double second_envelope = 64 * unit_roundoff;
    const long double third_envelope = 2048 * unit_roundoff;
    return minors.maximum_absolute_entry < 1 &&
        minors.first > first_envelope &&
        minors.second > second_envelope &&
        minors.third > third_envelope;
}

long maximum_rss_kib() {
    rusage usage{};
    if (getrusage(RUSAGE_SELF, &usage) != 0) {
        throw std::runtime_error("getrusage failed");
    }
    return usage.ru_maxrss;
}

long process_swap_kib() {
    std::ifstream status("/proc/self/status");
    std::string key;
    while (status >> key) {
        if (key == "VmSwap:") {
            long value = 0;
            status >> value;
            return value;
        }
        status.ignore(std::numeric_limits<std::streamsize>::max(), '\n');
    }
    throw std::runtime_error("VmSwap missing from /proc/self/status");
}

void alarm_handler(int) {
    _exit(124);
}

void install_resource_guards() {
    rlimit limits{};
    if (getrlimit(RLIMIT_AS, &limits) != 0) {
        throw std::runtime_error("getrlimit failed");
    }
    if (limits.rlim_max != RLIM_INFINITY && limits.rlim_max < address_space_cap) {
        throw std::runtime_error("hard address-space limit is below 24 GiB");
    }
    if (limits.rlim_cur == RLIM_INFINITY || limits.rlim_cur > address_space_cap) {
        limits.rlim_cur = address_space_cap;
        if (setrlimit(RLIMIT_AS, &limits) != 0) {
            throw std::runtime_error("setrlimit failed");
        }
    }
    std::signal(SIGALRM, alarm_handler);
    alarm(wall_cap_seconds);
}

ScanResult scan_grid(
    const std::array<std::int64_t, grid_size>& cosine,
    const std::array<std::int64_t, grid_size>& sine
) {
    const auto started = std::chrono::steady_clock::now();
    long double global_first = std::numeric_limits<long double>::infinity();
    long double global_second = std::numeric_limits<long double>::infinity();
    long double global_third = std::numeric_limits<long double>::infinity();
    long double global_maximum_entry = 0;
    int global_row = -1;
    int global_column = -1;
    bool any_failure = false;

#pragma omp parallel
    {
        long double local_first = std::numeric_limits<long double>::infinity();
        long double local_second = std::numeric_limits<long double>::infinity();
        long double local_third = std::numeric_limits<long double>::infinity();
        long double local_maximum_entry = 0;
        int local_row = -1;
        int local_column = -1;
        bool local_failure = false;
#pragma omp for collapse(2) schedule(static)
        for (int row = 0; row < grid_size; ++row) {
            for (int column = 0; column < grid_size; ++column) {
                const auto strain = strain_midpoint_numerators(row, column, cosine, sine);
                const Minors minors = leading_minors(strain, midpoint_threshold);
                if (!sylvester_passes(minors)) {
                    local_failure = true;
                }
                local_first = std::min(local_first, minors.first);
                local_second = std::min(local_second, minors.second);
                local_maximum_entry = std::max(
                    local_maximum_entry, minors.maximum_absolute_entry
                );
                if (minors.third < local_third) {
                    local_third = minors.third;
                    local_row = row;
                    local_column = column;
                }
            }
        }
#pragma omp critical
        {
            global_first = std::min(global_first, local_first);
            global_second = std::min(global_second, local_second);
            global_maximum_entry = std::max(global_maximum_entry, local_maximum_entry);
            any_failure = any_failure || local_failure;
            if (local_third < global_third) {
                global_third = local_third;
                global_row = local_row;
                global_column = local_column;
            }
        }
    }

    if (any_failure || global_row < 0 || global_column < 0) {
        throw std::runtime_error("the full-grid Sylvester certificate failed");
    }
    const auto witness = strain_midpoint_numerators(1124, 537, cosine, sine);
    const bool mutation_rejected = !sylvester_passes(
        leading_minors(witness, mutated_cap)
    );
    auto grid_mutation = witness;
    const SignedWide combined_scale = static_cast<SignedWide>(1) << combined_scale_exponent;
    grid_mutation[0] = static_cast<SignedWide>(midpoint_threshold + 1) * combined_scale;
    const bool grid_value_mutation_rejected = !sylvester_passes(
        leading_minors(grid_mutation, midpoint_threshold)
    );
    if (!mutation_rejected || !grid_value_mutation_rejected) {
        throw std::runtime_error(
            "a cap or grid-value mutation escaped rejection cap=" +
            std::to_string(mutation_rejected) + " grid=" +
            std::to_string(grid_value_mutation_rejected)
        );
    }
    const double elapsed = std::chrono::duration<double>(
        std::chrono::steady_clock::now() - started
    ).count();
    return {
        global_first,
        global_second,
        global_third,
        global_maximum_entry,
        global_row,
        global_column,
        mutation_rejected,
        grid_value_mutation_rejected,
        elapsed,
        maximum_rss_kib(),
    };
}

}  // namespace

int main() {
    try {
        install_resource_guards();
        if (
            std::numeric_limits<long double>::radix != 2 ||
            std::numeric_limits<long double>::digits != 64 ||
            !std::numeric_limits<long double>::is_iec559 ||
            std::fegetround() != FE_TONEAREST
        ) {
            throw std::runtime_error("the required binary64-mantissa extended format is absent");
        }
        omp_set_dynamic(0);
        omp_set_num_threads(workers);
        const long swap_before = process_swap_kib();
        if (swap_before != 0) {
            throw std::runtime_error("process had nonzero VmSwap before the run");
        }

        std::array<std::int64_t, grid_size> cosine{};
        std::array<std::int64_t, grid_size> sine{};
        std::int64_t maximum_radius = 0;
        Interval terminal_cosine{};
        Interval terminal_sine{};
        build_trig_table(
            cosine,
            sine,
            maximum_radius,
            terminal_cosine,
            terminal_sine
        );
        if (maximum_radius != 564096) {
            throw std::runtime_error("the frozen trigonometric radius changed");
        }

        const std::uint64_t coefficients_frozen = coefficient_digest(pair_terms);
        auto coefficient_mutation = pair_terms;
        ++coefficient_mutation[0].coefficients[2];
        if (coefficient_digest(coefficient_mutation) == coefficients_frozen) {
            throw std::runtime_error("the coefficient mutation escaped its digest");
        }
        const std::uint64_t trig_frozen = trig_digest(cosine, sine);
        auto cosine_mutation = cosine;
        ++cosine_mutation[1];
        if (trig_digest(cosine_mutation, sine) == trig_frozen) {
            throw std::runtime_error("the root-table mutation escaped its digest");
        }

        const ScanResult result = scan_grid(cosine, sine);
        const long swap_after = process_swap_kib();
        if (swap_after != 0) {
            throw std::runtime_error("process used swap during the run");
        }

        std::cout << std::setprecision(21);
        std::cout << "status=validated_strain_grid_pass\n";
        std::cout << "grid=" << grid_size << '\n';
        std::cout << "workers=" << workers << '\n';
        std::cout << "coefficient_pairs=" << pair_terms.size() << '\n';
        std::cout << "nonzero_rounded_coefficients=50\n";
        std::cout << "root_cosine_low=" << root_cosine_low << '\n';
        std::cout << "root_cosine_high=" << root_cosine_high << '\n';
        std::cout << "root_sine_low=" << root_sine_low << '\n';
        std::cout << "root_sine_high=" << root_sine_high << '\n';
        std::cout << "maximum_trig_radius_units=" << maximum_radius << '\n';
        std::cout << "terminal_cosine_low=" << terminal_cosine.low << '\n';
        std::cout << "terminal_cosine_high=" << terminal_cosine.high << '\n';
        std::cout << "terminal_sine_low=" << terminal_sine.low << '\n';
        std::cout << "terminal_sine_high=" << terminal_sine.high << '\n';
        std::cout << "coefficient_fnv1a=" << coefficients_frozen << '\n';
        std::cout << "trig_table_fnv1a=" << trig_frozen << '\n';
        std::cout << "midpoint_threshold=" << midpoint_threshold << '\n';
        std::cout << "minimum_first_minor=" << result.minimum_first << '\n';
        std::cout << "minimum_second_minor=" << result.minimum_second << '\n';
        std::cout << "minimum_third_minor=" << result.minimum_third << '\n';
        std::cout << "maximum_normalized_entry=" << result.maximum_absolute_entry << '\n';
        std::cout << "minimum_third_index=" << result.minimum_third_row << ','
                  << result.minimum_third_column << '\n';
        std::cout << "cap_mutation_rejected=" << result.mutation_rejected << '\n';
        std::cout << "coefficient_mutation_rejected=1\n";
        std::cout << "grid_value_mutation_rejected="
                  << result.grid_value_mutation_rejected << '\n';
        std::cout << "root_table_mutation_rejected=1\n";
        std::cout << "elapsed_seconds=" << result.elapsed_seconds << '\n';
        std::cout << "maximum_rss_kib=" << result.maximum_rss_kib << '\n';
        std::cout << "process_swap_before_kib=" << swap_before << '\n';
        std::cout << "process_swap_after_kib=" << swap_after << '\n';
        std::cout << "terminal=GridPass\n";
        alarm(0);
        return EXIT_SUCCESS;
    } catch (const std::exception& error) {
        std::cerr << "terminal=Failure reason=" << error.what() << '\n';
        alarm(0);
        return EXIT_FAILURE;
    }
}
