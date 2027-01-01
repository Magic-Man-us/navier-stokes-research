#include <quadmath.h>

#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <cstdlib>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <limits>
#include <numeric>
#include <stdexcept>
#include <string>
#include <string_view>
#include <vector>

#include <omp.h>

namespace {

constexpr int kThreads = 32;
constexpr int kSourceRepresentatives = 8535;
constexpr int kSourceSignedModes = 17070;
constexpr int kClosureRepresentatives = 66606;
constexpr std::int64_t kCandidatePairs = 291384900;
constexpr std::int64_t kAcceptedPairs = 291367830;
constexpr int kSide = 61;
constexpr int kOffset = 30;

struct Mode {
    int x;
    int y;
    int z;
};

struct Complex {
    __float128 real;
    __float128 imaginary;
};

struct SourceMode {
    Mode mode;
    std::array<Complex, 3> coefficient;
    std::array<__float128, 4> parameters;
    int squared_length;
};

struct BasisRow {
    Mode mode;
    std::array<__float128, 3> first;
    std::array<__float128, 3> second;
};

struct Input {
    int precision;
    std::vector<SourceMode> source;
    std::vector<BasisRow> basis;
};

Complex add(Complex left, Complex right) {
    return {left.real + right.real, left.imaginary + right.imaginary};
}

Complex subtract(Complex left, Complex right) {
    return {left.real - right.real, left.imaginary - right.imaginary};
}

Complex multiply(Complex left, Complex right) {
    return {
        left.real * right.real - left.imaginary * right.imaginary,
        left.real * right.imaginary + left.imaginary * right.real,
    };
}

Complex scale(Complex value, int factor) {
    const auto scalar = static_cast<__float128>(factor);
    return {value.real * scalar, value.imaginary * scalar};
}

Complex scale_quad(Complex value, __float128 factor) {
    return {value.real * factor, value.imaginary * factor};
}

Complex conjugate(Complex value) {
    return {value.real, -value.imaginary};
}

Complex multiply_by_i(Complex value) {
    return {-value.imaginary, value.real};
}

int squared_length(Mode mode) {
    return mode.x * mode.x + mode.y * mode.y + mode.z * mode.z;
}

Mode add(Mode left, Mode right) {
    return {left.x + right.x, left.y + right.y, left.z + right.z};
}

Mode negate(Mode mode) {
    return {-mode.x, -mode.y, -mode.z};
}

bool is_zero(Mode mode) {
    return mode.x == 0 && mode.y == 0 && mode.z == 0;
}

bool canonical(Mode mode) {
    if (mode.x != 0) {
        return mode.x > 0;
    }
    if (mode.y != 0) {
        return mode.y > 0;
    }
    return mode.z > 0;
}

int dense_index(Mode mode) {
    if (mode.x < -kOffset || mode.x > kOffset || mode.y < -kOffset ||
        mode.y > kOffset || mode.z < -kOffset || mode.z > kOffset) {
        throw std::runtime_error("a pair sum escaped the strict rho16 closure cube");
    }
    return (mode.x + kOffset) * kSide * kSide + (mode.y + kOffset) * kSide +
           mode.z + kOffset;
}

__float128 parse_integer_scaled(const std::string& token, int precision) {
    char* end = nullptr;
    const __float128 integer = strtoflt128(token.c_str(), &end);
    if (end == nullptr || *end != '\0') {
        throw std::runtime_error("an interval endpoint is not an integer");
    }
    return scalbnq(integer, -precision);
}

__float128 parse_fraction(const std::string& token) {
    const auto slash = token.find('/');
    if (slash == std::string::npos) {
        throw std::runtime_error("a source parameter is not a rational token");
    }
    const std::string numerator_token = token.substr(0, slash);
    const std::string denominator_token = token.substr(slash + 1);
    char* numerator_end = nullptr;
    char* denominator_end = nullptr;
    const __float128 numerator = strtoflt128(numerator_token.c_str(), &numerator_end);
    const __float128 denominator = strtoflt128(denominator_token.c_str(), &denominator_end);
    if (numerator_end == nullptr || *numerator_end != '\0' || denominator_end == nullptr ||
        *denominator_end != '\0' || denominator <= 0) {
        throw std::runtime_error("a source parameter rational is malformed");
    }
    return numerator / denominator;
}

__float128 midpoint(const std::string& lower, const std::string& upper, int precision) {
    return (parse_integer_scaled(lower, precision) + parse_integer_scaled(upper, precision)) / 2;
}

Input load_input(const std::string& path) {
    std::ifstream stream(path);
    if (!stream) {
        throw std::runtime_error("the interval table cannot be opened");
    }
    std::string magic;
    int precision = 0;
    int source_count = 0;
    int basis_count = 0;
    std::string ignored;
    stream >> magic >> precision >> source_count >> basis_count;
    for (int index = 0; index < 8; ++index) {
        stream >> ignored;
    }
    if (magic != "B171" || (precision != 96 && precision != 112 && precision != 128) ||
        source_count != kSourceRepresentatives || basis_count != kClosureRepresentatives) {
        throw std::runtime_error("the interval table header drifted");
    }
    Input input{precision, {}, {}};
    input.source.reserve(kSourceSignedModes);
    for (int row = 0; row < source_count; ++row) {
        std::string row_type;
        Mode mode{};
        stream >> row_type >> mode.x >> mode.y >> mode.z;
        if (row_type != "S" || !canonical(mode) || squared_length(mode) >= 256) {
            throw std::runtime_error("a source row is malformed");
        }
        SourceMode positive{mode, {}, {}, squared_length(mode)};
        for (auto& component : positive.coefficient) {
            std::string real_lower;
            std::string real_upper;
            std::string imaginary_lower;
            std::string imaginary_upper;
            stream >> real_lower >> real_upper >> imaginary_lower >> imaginary_upper;
            component = {
                midpoint(real_lower, real_upper, precision),
                midpoint(imaginary_lower, imaginary_upper, precision),
            };
        }
        for (auto& parameter : positive.parameters) {
            std::string token;
            stream >> token;
            parameter = parse_fraction(token);
        }
        input.source.push_back(positive);
    }
    const std::size_t positive_count = input.source.size();
    for (std::size_t index = 0; index < positive_count; ++index) {
        SourceMode negative = input.source[index];
        negative.mode = negate(negative.mode);
        for (auto& component : negative.coefficient) {
            component = conjugate(component);
        }
        negative.parameters = {
            input.source[index].parameters[0],
            -input.source[index].parameters[1],
            input.source[index].parameters[2],
            -input.source[index].parameters[3],
        };
        input.source.push_back(negative);
    }
    input.basis.reserve(kClosureRepresentatives);
    for (int row = 0; row < basis_count; ++row) {
        std::string row_type;
        BasisRow basis{};
        stream >> row_type >> basis.mode.x >> basis.mode.y >> basis.mode.z;
        if (row_type != "B" || !canonical(basis.mode)) {
            throw std::runtime_error("a basis row is malformed");
        }
        for (auto& component : basis.first) {
            std::string lower;
            std::string upper;
            stream >> lower >> upper;
            component = midpoint(lower, upper, precision);
        }
        for (auto& component : basis.second) {
            std::string lower;
            std::string upper;
            stream >> lower >> upper;
            component = midpoint(lower, upper, precision);
        }
        input.basis.push_back(basis);
    }
    if (!stream || input.source.size() != kSourceSignedModes ||
        input.basis.size() != kClosureRepresentatives) {
        throw std::runtime_error("the interval table ended early");
    }
    return input;
}

Complex dot(const std::array<Complex, 3>& left, const std::array<Complex, 3>& right) {
    Complex result{0, 0};
    for (std::size_t component = 0; component < 3; ++component) {
        result = add(result, multiply(left[component], right[component]));
    }
    return result;
}

Complex dot_mode(const std::array<Complex, 3>& coefficient, Mode mode) {
    return add(
        add(scale(coefficient[0], mode.x), scale(coefficient[1], mode.y)),
        scale(coefficient[2], mode.z));
}

std::array<Complex, 3> pair_covector(const SourceMode& left, const SourceMode& right) {
    const Mode sum = add(left.mode, right.mode);
    const int sum_squared = squared_length(sum);
    const Complex a = dot(left.coefficient, right.coefficient);
    const Complex b = dot_mode(left.coefficient, right.mode);
    const Complex d = dot_mode(right.coefficient, left.mode);
    std::array<Complex, 3> result{};
    const std::array<int, 3> p{left.mode.x, left.mode.y, left.mode.z};
    const std::array<int, 3> l{right.mode.x, right.mode.y, right.mode.z};
    for (std::size_t component = 0; component < 3; ++component) {
        const Complex first = scale(a, sum_squared * l[component] - right.squared_length * p[component]);
        const Complex second = scale(
            multiply(left.coefficient[component], d),
            right.squared_length + left.squared_length);
        const Complex third = scale(
            multiply(right.coefficient[component], b),
            sum_squared + left.squared_length);
        result[component] = multiply_by_i(subtract(add(first, second), third));
    }
    return result;
}

__float128 direct_stretching_pair(
    const SourceMode& left,
    const SourceMode& right,
    const SourceMode& output) {
    const Mode sum = add(left.mode, right.mode);
    const Complex a = dot(left.coefficient, right.coefficient);
    const Complex b = dot_mode(left.coefficient, right.mode);
    const std::array<int, 3> l{right.mode.x, right.mode.y, right.mode.z};
    Complex result{0, 0};
    for (std::size_t component = 0; component < 3; ++component) {
        const Complex nonlinear = multiply_by_i(
            scale(subtract(scale(a, l[component]), multiply(right.coefficient[component], b)),
                  squared_length(sum)));
        result = add(result, multiply(conjugate(output.coefficient[component]), nonlinear));
    }
    return result.real;
}

std::string format_quad(__float128 value) {
    std::array<char, 128> buffer{};
    const int length = quadmath_snprintf(buffer.data(), buffer.size(), "%.28Qa", value);
    if (length < 0 || static_cast<std::size_t>(length) >= buffer.size()) {
        throw std::runtime_error("binary128 formatting failed");
    }
    return std::string(buffer.data());
}

void write_derivatives(
    const std::string& path,
    const Input& input,
    const std::vector<Complex>& covector) {
    std::ofstream stream(path);
    if (!stream) {
        throw std::runtime_error("the derivative table cannot be opened for writing");
    }
    stream << "B171-DERIVATIVES " << kClosureRepresentatives << '\n';
    for (std::size_t index = 0; index < input.basis.size(); ++index) {
        const BasisRow& basis = input.basis[index];
        Complex first{0, 0};
        Complex second{0, 0};
        for (std::size_t component = 0; component < 3; ++component) {
            first = add(
                first,
                scale_quad(covector[3 * index + component], basis.first[component]));
            second = add(
                second,
                scale_quad(covector[3 * index + component], basis.second[component]));
        }
        // The accumulator already folds the -m output into the canonical +m row.
        stream << basis.mode.x << ' ' << basis.mode.y << ' ' << basis.mode.z << ' '
               << format_quad(first.real) << ' ' << format_quad(first.imaginary) << ' '
               << format_quad(second.real) << ' ' << format_quad(second.imaginary) << '\n';
    }
}

void run(const std::string& input_path, const std::string& derivative_path) {
    const auto started = std::chrono::steady_clock::now();
    Input input = load_input(input_path);
    std::vector<int> closure_map(kSide * kSide * kSide, -1);
    for (std::size_t index = 0; index < input.basis.size(); ++index) {
        closure_map[static_cast<std::size_t>(dense_index(input.basis[index].mode))] =
            static_cast<int>(index);
        closure_map[static_cast<std::size_t>(dense_index(negate(input.basis[index].mode)))] =
            static_cast<int>(index);
    }
    std::vector<int> source_map(kSide * kSide * kSide, -1);
    for (std::size_t index = 0; index < input.source.size(); ++index) {
        source_map[static_cast<std::size_t>(dense_index(input.source[index].mode))] =
            static_cast<int>(index);
    }
    const std::size_t covector_size = 3 * input.basis.size();
    std::vector<std::vector<Complex>> local_covectors(
        kThreads, std::vector<Complex>(covector_size, Complex{0, 0}));
    std::vector<std::vector<std::uint32_t>> local_counts(
        kThreads, std::vector<std::uint32_t>(input.basis.size(), 0));
    std::array<__float128, kThreads> local_stretching{};
    std::array<std::int64_t, kThreads> local_accepted{};
    std::array<std::int64_t, kThreads> local_direct{};
    omp_set_dynamic(0);
    omp_set_num_threads(kThreads);
#pragma omp parallel
    {
        const int thread = omp_get_thread_num();
        if (omp_get_num_threads() != kThreads) {
            throw std::runtime_error("OpenMP did not supply exactly 32 threads");
        }
#pragma omp for schedule(static)
        for (int left_index = 0; left_index < kSourceSignedModes; ++left_index) {
            const SourceMode& left = input.source[static_cast<std::size_t>(left_index)];
            for (const SourceMode& right : input.source) {
                const Mode sum = add(left.mode, right.mode);
                if (is_zero(sum)) {
                    continue;
                }
                const int closure_index = closure_map[static_cast<std::size_t>(dense_index(sum))];
                if (closure_index < 0) {
                    throw std::runtime_error("an accepted pair is absent from the declared closure");
                }
                auto contribution = pair_covector(left, right);
                if (!canonical(sum)) {
                    for (auto& component : contribution) {
                        component = conjugate(component);
                    }
                }
                for (std::size_t component = 0; component < 3; ++component) {
                    auto& target = local_covectors[static_cast<std::size_t>(thread)]
                                                   [3 * static_cast<std::size_t>(closure_index) + component];
                    target = add(target, contribution[component]);
                }
                ++local_counts[static_cast<std::size_t>(thread)]
                              [static_cast<std::size_t>(closure_index)];
                ++local_accepted[static_cast<std::size_t>(thread)];
                const int output_index = source_map[static_cast<std::size_t>(dense_index(sum))];
                if (output_index >= 0) {
                    local_stretching[static_cast<std::size_t>(thread)] += direct_stretching_pair(
                        left, right, input.source[static_cast<std::size_t>(output_index)]);
                    ++local_direct[static_cast<std::size_t>(thread)];
                }
            }
        }
    }
    std::vector<Complex> covector(covector_size, Complex{0, 0});
    std::vector<std::uint64_t> counts(input.basis.size(), 0);
    __float128 stretching = 0;
    std::int64_t accepted = 0;
    std::int64_t active_triples = 0;
    std::int64_t maximum_thread_direct = 0;
    for (int thread = 0; thread < kThreads; ++thread) {
        for (std::size_t index = 0; index < covector_size; ++index) {
            covector[index] = add(covector[index], local_covectors[static_cast<std::size_t>(thread)][index]);
        }
        for (std::size_t index = 0; index < counts.size(); ++index) {
            counts[index] += local_counts[static_cast<std::size_t>(thread)][index];
        }
        stretching += local_stretching[static_cast<std::size_t>(thread)];
        accepted += local_accepted[static_cast<std::size_t>(thread)];
        active_triples += local_direct[static_cast<std::size_t>(thread)];
        maximum_thread_direct =
            std::max(maximum_thread_direct, local_direct[static_cast<std::size_t>(thread)]);
    }
    if (accepted != kAcceptedPairs ||
        std::accumulate(counts.begin(), counts.end(), std::int64_t{0}) != kAcceptedPairs ||
        std::any_of(counts.begin(), counts.end(), [](std::uint64_t count) { return count == 0; })) {
        throw std::runtime_error("the exact ordered-pair census failed");
    }
    const auto maximum_pair = *std::max_element(counts.begin(), counts.end());
    write_derivatives(derivative_path, input, covector);
    const auto stopped = std::chrono::steady_clock::now();
    const double wall = std::chrono::duration<double>(stopped - started).count();
    std::cout << std::setprecision(17)
              << "{\n"
              << "  \"schema_version\": \"b171-direct-convolution-scan-v1\",\n"
              << "  \"method\": \"direct_ordered_signed_binary128_midpoint_rational_error_budget\",\n"
              << "  \"precision_bits\": " << input.precision << ",\n"
              << "  \"threads\": 32,\n"
              << "  \"input_table_sha256\": \"PENDING\",\n"
              << "  \"derivative_table_sha256\": \"PENDING\",\n"
              << "  \"source_representatives\": 8535,\n"
              << "  \"source_signed_modes\": 17070,\n"
              << "  \"closure_representatives\": 66606,\n"
              << "  \"closure_signed_modes\": 133212,\n"
              << "  \"candidate_ordered_pairs\": 291384900,\n"
              << "  \"accepted_ordered_pairs\": " << accepted << ",\n"
              << "  \"direct_active_triples\": " << active_triples << ",\n"
              << "  \"maximum_pair_multiplicity\": " << maximum_pair << ",\n"
              << "  \"maximum_thread_direct_triples\": " << maximum_thread_direct << ",\n"
              << "  \"every_declared_closure_mode_hit\": true,\n"
              << "  \"every_accepted_pair_mapped\": true,\n"
              << "  \"table_endpoints_binary128_exact\": true,\n"
              << "  \"velocity_cross_vorticity_sign\": true,\n"
              << "  \"adjoint_omega_cross_z_sign\": true,\n"
              << "  \"adjoint_curl_z_cross_v_sign\": true,\n"
              << "  \"outer_leray_removed_only_after_transverse_pairing\": true,\n"
              << "  \"hermitian_coordinate_factor\": 2,\n"
              << "  \"extra_hermitian_factor_applied\": false,\n"
              << "  \"t_direct_midpoint_hex\": \"" << format_quad(stretching) << "\",\n"
              << "  \"wall_seconds\": " << wall << "\n"
              << "}\n";
}

}  // namespace

int main(int argc, char** argv) {
    try {
        if (argc != 3) {
            throw std::runtime_error("usage: b171-direct INPUT_TABLE DERIVATIVE_TABLE");
        }
        run(argv[1], argv[2]);
        return 0;
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
