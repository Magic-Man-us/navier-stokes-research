#define main b172_embedded_main
#include "../b172-exact-low-block/b172-direct-low-block.cpp"
#undef main

#include <numeric>
#include <tuple>
#include <unordered_set>

namespace {

constexpr std::size_t kB173LowRepresentatives = 3561;
constexpr std::size_t kB173HeadSignedModes = 894;
constexpr std::size_t kB173LowAmbientCoordinates = 14244;
constexpr std::size_t kB173LowFreeCoordinates = 14240;
constexpr std::size_t kB173CollarRepresentatives = 25312;
constexpr std::size_t kB173CollarCoordinates = 101248;
constexpr std::size_t kB173GramShards = 8;
constexpr std::array<std::size_t, 4> kB173FixedCoordinates = {0, 90, 1745, 1744};

struct SparseEntry {
    std::uint32_t row;
    std::uint32_t column;
    double midpoint;
    float radius;
};

bool is_b173_fixed(std::size_t coordinate) {
    return std::find(
               kB173FixedCoordinates.begin(),
               kB173FixedCoordinates.end(),
               coordinate)
        != kB173FixedCoordinates.end();
}

bool is_canonical_mode(const Mode& mode) {
    if (mode.first != 0) {
        return mode.first > 0;
    }
    if (mode.second != 0) {
        return mode.second > 0;
    }
    return mode.third > 0;
}

Mode representative(Mode mode) {
    if (mode.first == 0 && mode.second == 0 && mode.third == 0) {
        throw std::runtime_error("zero has no Hermitian representative");
    }
    return is_canonical_mode(mode) ? mode : negative(mode);
}

std::vector<DirectionRow> read_collar_directions(const std::string& path) {
    std::ifstream stream(path);
    std::int64_t scale_value = 0;
    std::size_t count = 0;
    stream >> scale_value >> count;
    if (!stream || scale_value != kFixedScale || count != kB173CollarCoordinates) {
        throw std::runtime_error("the B173 collar-direction header drifted");
    }
    std::vector<DirectionRow> result(count);
    for (std::size_t row = 0; row < count; ++row) {
        std::size_t coordinate = 0;
        Mode mode{};
        stream >> coordinate >> mode.first >> mode.second >> mode.third;
        const ComplexVector coefficient = read_coefficient(stream, scale_value);
        if (coordinate >= count) {
            throw std::runtime_error("a B173 collar coordinate is out of range");
        }
        result[coordinate] = {coordinate, mode, coefficient};
    }
    return result;
}

void verify_semantic_fixed_coordinates(const std::vector<DirectionRow>& low) {
    const std::array<std::pair<Mode, std::size_t>, 4> expected = {{
        {{0, 0, 1}, 0},
        {{0, 1, 0}, 2},
        {{1, 0, 0}, 1},
        {{1, 0, 0}, 0},
    }};
    for (std::size_t index = 0; index < expected.size(); ++index) {
        const std::size_t coordinate = kB173FixedCoordinates[index];
        if (!(low[coordinate].mode == expected[index].first)
            || coordinate % 4 != expected[index].second) {
            throw std::runtime_error("the B173 semantic fixed coordinate drifted");
        }
    }
}

std::size_t triangular_index(std::size_t left, std::size_t right) {
    if (left < right) {
        std::swap(left, right);
    }
    return left * (left + 1) / 2 + right;
}

ComplexVector stretching_gradient_coefficient(
    const std::vector<CenterRow>& center,
    const FieldIndex& center_index,
    const Mode& target) {
    ComplexVector nonlinear = vector_zero();
    ComplexVector adjoint_first = vector_zero();
    ComplexVector adjoint_second = vector_zero();
    for (const CenterRow& left : center) {
        const Mode right_mode = subtract_modes(target, left.mode);
        const ComplexVector* right = lookup(center, center_index, right_mode);
        if (right == nullptr) {
            continue;
        }
        nonlinear = vector_add(nonlinear, cross(left.coefficient, curl(right_mode, *right)));
        adjoint_first = vector_add(
            adjoint_first,
            cross(
                curl(left.mode, left.coefficient),
                vector_scale(*right, static_cast<long double>(squared_length(right_mode)))));
        adjoint_second = vector_add(
            adjoint_second,
            cross(
                vector_scale(
                    left.coefficient,
                    static_cast<long double>(squared_length(left.mode))),
                *right));
    }
    const ComplexVector adjoint = vector_add(adjoint_first, curl(target, adjoint_second));
    return vector_add(
        nonlinear,
        vector_divide(adjoint, point(static_cast<long double>(squared_length(target)))));
}

Interval stretching_derivative(
    const std::vector<CenterRow>& center,
    const FieldIndex& center_index,
    const DirectionRow& direction,
    Interval volume) {
    const ComplexVector positive_gradient =
        stretching_gradient_coefficient(center, center_index, direction.mode);
    const Mode negative_mode = negative(direction.mode);
    const ComplexVector negative_gradient =
        stretching_gradient_coefficient(center, center_index, negative_mode);
    Interval result = enstrophy_mode(direction.mode, direction.positive, positive_gradient);
    result = add(
        result,
        enstrophy_mode(
            negative_mode,
            vector_conjugate(direction.positive),
            negative_gradient));
    return multiply(volume, result);
}

long double maximum_absolute(Interval value) {
    return upward(std::max(std::abs(value.lower), std::abs(value.upper)));
}

std::int64_t schur_operator_units(std::int64_t row_units, std::int64_t column_units) {
    const long double product =
        static_cast<long double>(row_units) * static_cast<long double>(column_units);
    std::int64_t result = static_cast<std::int64_t>(std::ceil(std::sqrt(product)));
    const __int128 exact_product =
        static_cast<__int128>(row_units) * static_cast<__int128>(column_units);
    while (static_cast<__int128>(result) * static_cast<__int128>(result) < exact_product) {
        ++result;
    }
    return result;
}

std::vector<SparseEntry> assemble_sparse_cross(
    const std::vector<CenterRow>& head,
    const FieldIndex& head_index,
    const std::vector<DirectionRow>& low,
    const std::vector<DirectionRow>& collar,
    Interval volume,
    Interval stretching,
    int threads,
    std::int64_t& candidate_pairs) {
    std::vector<std::int32_t> free_row(kB173LowAmbientCoordinates, -1);
    std::int32_t next_free = 0;
    for (std::size_t coordinate = 0; coordinate < kB173LowAmbientCoordinates; ++coordinate) {
        if (!is_b173_fixed(coordinate)) {
            free_row[coordinate] = next_free++;
        }
    }
    if (next_free != static_cast<std::int32_t>(kB173LowFreeCoordinates)) {
        throw std::runtime_error("the B173 free-coordinate census drifted");
    }
    std::unordered_map<Mode, std::size_t, ModeHash> collar_index;
    collar_index.reserve(2 * kB173CollarRepresentatives);
    for (std::size_t representative_index = 0;
         representative_index < kB173CollarRepresentatives;
         ++representative_index) {
        collar_index.emplace(collar[4 * representative_index].mode, representative_index);
    }
    std::vector<std::vector<SparseEntry>> thread_entries(static_cast<std::size_t>(threads));
    std::vector<std::int64_t> thread_pairs(static_cast<std::size_t>(threads), 0);
    const Interval inverse_stretching = divide(point(1.0L), stretching);
#pragma omp parallel for schedule(dynamic, 1)
    for (std::int64_t low_representative = 0;
         low_representative < static_cast<std::int64_t>(kB173LowRepresentatives);
         ++low_representative) {
        const int thread = omp_get_thread_num();
        std::vector<SparseEntry>& output = thread_entries[static_cast<std::size_t>(thread)];
        const Mode positive_low = low[4 * static_cast<std::size_t>(low_representative)].mode;
        std::unordered_set<std::size_t> candidates;
        candidates.reserve(head.size());
        const std::array<Mode, 2> signed_low = {positive_low, negative(positive_low)};
        for (const CenterRow& center_row : head) {
            for (const Mode& low_mode : signed_low) {
                const Mode candidate = subtract_modes(center_row.mode, low_mode);
                if (candidate.first == 0 && candidate.second == 0 && candidate.third == 0) {
                    continue;
                }
                const auto found = collar_index.find(representative(candidate));
                if (found != collar_index.end()) {
                    candidates.insert(found->second);
                }
            }
        }
        thread_pairs[static_cast<std::size_t>(thread)] +=
            static_cast<std::int64_t>(candidates.size());
        for (const std::size_t collar_representative : candidates) {
            for (std::size_t low_component = 0; low_component < 4; ++low_component) {
                const std::size_t low_coordinate =
                    4 * static_cast<std::size_t>(low_representative) + low_component;
                const std::int32_t row = free_row[low_coordinate];
                if (row < 0) {
                    continue;
                }
                for (std::size_t collar_component = 0; collar_component < 4; ++collar_component) {
                    const std::size_t collar_coordinate =
                        4 * collar_representative + collar_component;
                    Interval entry = scale(
                        multiply(
                            stretching_second(
                                head,
                                head_index,
                                low[low_coordinate],
                                collar[collar_coordinate],
                                volume),
                            inverse_stretching),
                        -4.0L);
                    if (entry.lower == 0.0L && entry.upper == 0.0L) {
                        continue;
                    }
                    double midpoint = static_cast<double>((entry.lower + entry.upper) / 2.0L);
                    midpoint = std::max(midpoint, static_cast<double>(entry.lower));
                    midpoint = std::min(midpoint, static_cast<double>(entry.upper));
                    output.push_back({
                        static_cast<std::uint32_t>(row),
                        static_cast<std::uint32_t>(collar_coordinate),
                        midpoint,
                        upward_float(interval_radius(entry, midpoint)),
                    });
                }
            }
        }
    }
    candidate_pairs =
        std::accumulate(thread_pairs.begin(), thread_pairs.end(), INT64_C(0));
    std::size_t entry_count = 0;
    for (const auto& rows : thread_entries) {
        entry_count += rows.size();
    }
    std::vector<SparseEntry> result;
    result.reserve(entry_count);
    for (auto& rows : thread_entries) {
        result.insert(
            result.end(),
            std::make_move_iterator(rows.begin()),
            std::make_move_iterator(rows.end()));
    }
    std::sort(
        result.begin(),
        result.end(),
        [](const SparseEntry& left, const SparseEntry& right) {
            return std::tie(left.column, left.row) < std::tie(right.column, right.row);
        });
    return result;
}

struct CrossBounds {
    std::int64_t row_radius_units;
    std::int64_t column_radius_units;
    std::int64_t operator_radius_units;
    long double absolute_gram_infinity;
    std::size_t maximum_column_occupancy;
    std::vector<std::size_t> column_offsets;
};

CrossBounds cross_bounds(const std::vector<SparseEntry>& entries) {
    std::vector<long double> row_radius(kB173LowFreeCoordinates, 0.0L);
    std::vector<long double> column_radius(kB173CollarCoordinates, 0.0L);
    std::vector<long double> column_absolute(kB173CollarCoordinates, 0.0L);
    std::vector<std::size_t> offsets(kB173CollarCoordinates + 1, 0);
    for (const SparseEntry& entry : entries) {
        row_radius[entry.row] =
            upward(row_radius[entry.row] + static_cast<long double>(entry.radius));
        column_radius[entry.column] =
            upward(column_radius[entry.column] + static_cast<long double>(entry.radius));
        column_absolute[entry.column] =
            upward(column_absolute[entry.column] + std::abs(static_cast<long double>(entry.midpoint)));
        ++offsets[static_cast<std::size_t>(entry.column) + 1];
    }
    std::partial_sum(offsets.begin(), offsets.end(), offsets.begin());
    std::vector<long double> absolute_gram_rows(kB173LowFreeCoordinates, 0.0L);
    for (const SparseEntry& entry : entries) {
        absolute_gram_rows[entry.row] = upward(
            absolute_gram_rows[entry.row]
            + std::abs(static_cast<long double>(entry.midpoint))
                * column_absolute[entry.column]);
    }
    const long double maximum_row = *std::max_element(row_radius.begin(), row_radius.end());
    const long double maximum_column =
        *std::max_element(column_radius.begin(), column_radius.end());
    const long double absolute_gram =
        *std::max_element(absolute_gram_rows.begin(), absolute_gram_rows.end());
    const std::int64_t row_units = upper_units(maximum_row);
    const std::int64_t column_units = upper_units(maximum_column);
    std::size_t maximum_occupancy = 0;
    for (std::size_t column = 0; column < kB173CollarCoordinates; ++column) {
        maximum_occupancy =
            std::max(maximum_occupancy, offsets[column + 1] - offsets[column]);
    }
    return {
        row_units,
        column_units,
        schur_operator_units(row_units, column_units),
        absolute_gram,
        maximum_occupancy,
        std::move(offsets),
    };
}

std::vector<double> sparse_gram(
    const std::vector<SparseEntry>& entries,
    const std::vector<std::size_t>& offsets) {
    const std::size_t triangular_size =
        kB173LowFreeCoordinates * (kB173LowFreeCoordinates + 1) / 2;
    std::vector<std::vector<double>> shards;
    shards.reserve(kB173GramShards);
    for (std::size_t shard = 0; shard < kB173GramShards; ++shard) {
        shards.emplace_back(triangular_size, 0.0);
    }
#pragma omp parallel for num_threads(kB173GramShards) schedule(static)
    for (std::int64_t shard_index = 0;
         shard_index < static_cast<std::int64_t>(kB173GramShards);
         ++shard_index) {
        std::vector<double>& gram = shards[static_cast<std::size_t>(shard_index)];
        for (std::size_t column = static_cast<std::size_t>(shard_index);
             column < kB173CollarCoordinates;
             column += kB173GramShards) {
            const std::size_t begin = offsets[column];
            const std::size_t end = offsets[column + 1];
            for (std::size_t left = begin; left < end; ++left) {
                for (std::size_t right = begin; right <= left; ++right) {
                    gram[triangular_index(entries[left].row, entries[right].row)] +=
                        entries[left].midpoint * entries[right].midpoint;
                }
            }
        }
    }
    for (std::size_t stride = 1; stride < kB173GramShards; stride *= 2) {
        for (std::size_t base = 0; base < kB173GramShards; base += 2 * stride) {
            std::vector<double>& destination = shards[base];
            const std::vector<double>& source = shards[base + stride];
#pragma omp parallel for schedule(static)
            for (std::int64_t index = 0;
                 index < static_cast<std::int64_t>(triangular_size);
                 ++index) {
                destination[static_cast<std::size_t>(index)] +=
                    source[static_cast<std::size_t>(index)];
            }
        }
    }
    std::vector<double> result = std::move(shards[0]);
    shards.clear();
    shards.shrink_to_fit();
    return result;
}

long double schur_assembly_bound(long double absolute_gram_infinity) {
    constexpr std::uint64_t operations = 2 * kB173CollarCoordinates + 6;
    constexpr std::uint64_t gamma_denominator = UINT64_C(40000000000);
    static_assert(
        static_cast<unsigned __int128>(operations) * gamma_denominator
        < (static_cast<unsigned __int128>(1) << 53U) - operations);
    const long double gamma_upper = upward(
        1.0L / static_cast<long double>(gamma_denominator));
    const long double product_roundoff = upward(
        10.0L * upward(gamma_upper * absolute_gram_infinity));
    const long double final_roundoff = upward(
        std::ldexp(1.0L, -50) * (1.0L + 10.0L * absolute_gram_infinity));
    return upward(product_roundoff + final_roundoff);
}

std::vector<double> shifted_schur(std::vector<double>&& triangular_gram) {
    const std::size_t entries = kB173LowFreeCoordinates * kB173LowFreeCoordinates;
    std::vector<double> result(entries, 0.0);
#pragma omp parallel for schedule(static)
    for (std::int64_t left = 0;
         left < static_cast<std::int64_t>(kB173LowFreeCoordinates);
         ++left) {
        for (std::size_t right = 0;
             right <= static_cast<std::size_t>(left);
             ++right) {
            double value = -10.0
                * triangular_gram[triangular_index(
                    static_cast<std::size_t>(left),
                    right)];
            if (right == static_cast<std::size_t>(left)) {
                value += 0.1;
            }
            result[static_cast<std::size_t>(left) * kB173LowFreeCoordinates + right] = value;
            result[right * kB173LowFreeCoordinates + static_cast<std::size_t>(left)] = value;
        }
    }
    triangular_gram.clear();
    triangular_gram.shrink_to_fit();
    return result;
}

std::int64_t rank_one_bound_units(
    const std::vector<CenterRow>& center,
    const FieldIndex& center_index,
    const std::vector<DirectionRow>& low,
    const std::vector<DirectionRow>& collar,
    Interval volume,
    Interval stretching) {
    std::vector<Interval> low_ds(kB173LowAmbientCoordinates);
    std::vector<Interval> collar_ds(kB173CollarCoordinates);
#pragma omp parallel for schedule(dynamic, 8)
    for (std::int64_t index = 0;
         index < static_cast<std::int64_t>(kB173LowAmbientCoordinates);
         ++index) {
        low_ds[static_cast<std::size_t>(index)] = stretching_derivative(
            center,
            center_index,
            low[static_cast<std::size_t>(index)],
            volume);
    }
#pragma omp parallel for schedule(dynamic, 8)
    for (std::int64_t index = 0;
         index < static_cast<std::int64_t>(kB173CollarCoordinates);
         ++index) {
        collar_ds[static_cast<std::size_t>(index)] = stretching_derivative(
            center,
            center_index,
            collar[static_cast<std::size_t>(index)],
            volume);
    }
    long double low_squared = 0.0L;
    for (std::size_t index = 0; index < low_ds.size(); ++index) {
        if (!is_b173_fixed(index)) {
            const long double magnitude = maximum_absolute(low_ds[index]);
            low_squared = upward(low_squared + upward(magnitude * magnitude));
        }
    }
    long double collar_squared = 0.0L;
    for (const Interval value : collar_ds) {
        const long double magnitude = maximum_absolute(value);
        collar_squared = upward(collar_squared + upward(magnitude * magnitude));
    }
    const long double low_norm = upward(std::sqrt(low_squared));
    const long double collar_norm = upward(std::sqrt(collar_squared));
    const Interval inverse_stretching = divide(point(1.0L), stretching);
    const Interval factor = scale(multiply(inverse_stretching, inverse_stretching), 4.0L);
    const long double upper = upward(
        factor.upper * upward(low_norm * collar_norm));
    return upper_units(upper);
}

}  // namespace

int main(int argc, char** argv) {
    try {
        if (argc != 6) {
            throw std::runtime_error(
                "usage: b173-direct-low-collar CENTER LOW_DIRECTIONS COLLAR_DIRECTIONS SCALARS THREADS");
        }
        if (LDBL_MANT_DIG != 64
            || std::numeric_limits<double>::radix != 2
            || std::numeric_limits<double>::digits != 53
            || !std::numeric_limits<double>::is_iec559
            || sizeof(double) != 8) {
            throw std::runtime_error("the B173 verifier requires x87 long double and binary64");
        }
        const int threads = std::stoi(argv[5]);
        if (threads != 32) {
            throw std::runtime_error("the frozen B173 verifier requires exactly 32 threads");
        }
        omp_set_num_threads(threads);
        const std::vector<CenterRow> center = read_center(argv[1]);
        const std::vector<DirectionRow> low = read_directions(argv[2]);
        const std::vector<DirectionRow> collar = read_collar_directions(argv[3]);
        const Scalars scalars = read_scalars(argv[4]);
        verify_semantic_fixed_coordinates(low);
        const FieldIndex center_index = field_index(center);
        std::vector<CenterRow> head;
        for (const CenterRow& row : center) {
            if (squared_length(row.mode) < 36) {
                head.push_back(row);
            }
        }
        if (head.size() != kB173HeadSignedModes) {
            throw std::runtime_error("the B173 signed head census drifted");
        }
        const FieldIndex head_index = field_index(head);
        std::int64_t candidate_pairs = 0;
        std::vector<SparseEntry> cross = assemble_sparse_cross(
            head,
            head_index,
            low,
            collar,
            scalars.volume,
            scalars.stretching,
            threads,
            candidate_pairs);
        const CrossBounds bounds = cross_bounds(cross);
        if (static_cast<__int128>(bounds.operator_radius_units) * 250
            >= static_cast<__int128>(kBoundScale) * 11) {
            throw std::runtime_error("the B173 interval cross error misses 11/250");
        }
        std::vector<double> gram = sparse_gram(cross, bounds.column_offsets);
        const long double assembly_error =
            schur_assembly_bound(bounds.absolute_gram_infinity);
        std::vector<double> schur = shifted_schur(std::move(gram));
        const CholeskyResult factor = cholesky(schur, kB173LowFreeCoordinates);
        if (!factor.positive) {
            throw std::runtime_error("the B173 shifted Schur complement has a nonpositive pivot");
        }
        const long double backward_error =
            cholesky_backward_bound(schur, kB173LowFreeCoordinates);
        const std::int64_t assembly_units = upper_units(assembly_error);
        const std::int64_t backward_units = upper_units(backward_error);
        const std::int64_t total_schur_units = assembly_units + backward_units;
        if (static_cast<__int128>(total_schur_units) * 100000
            >= static_cast<__int128>(kBoundScale) * 201) {
            throw std::runtime_error("the B173 shifted Schur error gate failed");
        }
        const std::int64_t rank_units = rank_one_bound_units(
            center,
            center_index,
            low,
            collar,
            scalars.volume,
            scalars.stretching);
        if (static_cast<__int128>(rank_units) * 1000
            >= static_cast<__int128>(kBoundScale)) {
            throw std::runtime_error("the B173 retained rank-one gate failed");
        }
        std::cout
            << "{\n"
            << "  \"schema_version\": \"b173-directed-low-collar-v1\",\n"
            << "  \"method\": \"sparse_cross_dense_low_schur_of_augmented_shifted_cholesky\",\n"
            << "  \"no_fft\": true,\n"
            << "  \"no_blas\": true,\n"
            << "  \"long_double_mantissa_bits\": 64,\n"
            << "  \"binary64_radix\": 2,\n"
            << "  \"threads\": 32,\n"
            << "  \"gram_shards\": 8,\n"
            << "  \"low_free_coordinates\": 14240,\n"
            << "  \"collar_coordinates\": 101248,\n"
            << "  \"head_signed_modes\": 894,\n"
            << "  \"semantic_fixed_coordinates_verified\": true,\n"
            << "  \"candidate_mode_pairs\": " << candidate_pairs << ",\n"
            << "  \"nonzero_interval_entries\": " << cross.size() << ",\n"
            << "  \"maximum_column_occupancy\": " << bounds.maximum_column_occupancy << ",\n"
            << "  \"bound_scale\": 1152921504606846976,\n"
            << "  \"shift_numerator\": 1,\n"
            << "  \"shift_denominator\": 10,\n"
            << "  \"interval_row_radius_upper_units\": " << bounds.row_radius_units << ",\n"
            << "  \"interval_column_radius_upper_units\": " << bounds.column_radius_units << ",\n"
            << "  \"interval_operator_error_upper_units\": " << bounds.operator_radius_units << ",\n"
            << "  \"interval_operator_allowance_numerator\": 11,\n"
            << "  \"interval_operator_allowance_denominator\": 250,\n"
            << "  \"schur_assembly_error_upper_units\": " << assembly_units << ",\n"
            << "  \"cholesky_backward_error_upper_units\": " << backward_units << ",\n"
            << "  \"total_schur_error_upper_units\": " << total_schur_units << ",\n"
            << "  \"schur_error_gate_numerator\": 201,\n"
            << "  \"schur_error_gate_denominator\": 100000,\n"
            << "  \"positive_pivots\": true,\n"
            << "  \"minimum_diagonal_lower_units\": "
            << lower_units(static_cast<long double>(factor.minimum_diagonal)) << ",\n"
            << "  \"midpoint_norm_upper_numerator\": 101,\n"
            << "  \"midpoint_norm_upper_denominator\": 1000,\n"
            << "  \"rank_one_operator_upper_units\": " << rank_units << ",\n"
            << "  \"rank_one_gate_numerator\": 1,\n"
            << "  \"rank_one_gate_denominator\": 1000,\n"
            << "  \"cholesky_theorem\": \"|Delta|<=gamma_(n+1)*|L|*|L|^T;gamma_m=m*u/(1-m*u);u=2^-53\",\n"
            << "  \"gram_roundoff_theorem\": \"|fl(C*C^T)-C*C^T|<=gamma_(2*collar_coordinates+6)*|C|*|C|^T\",\n"
            << "  \"cross_formula\": \"C_head=-4*D2S(v_<6)_LT/S\",\n"
            << "  \"rank_formula\": \"R_LT=4*DS_L_tensor_DS_T/S^2\",\n"
            << "  \"hermitian_signed_modes_counted_once\": true,\n"
            << "  \"x_orthonormal_direction_weights\": true\n"
            << "}\n";
        return 0;
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
