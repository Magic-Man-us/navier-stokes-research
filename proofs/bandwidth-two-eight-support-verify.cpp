#include <algorithm>
#include <array>
#include <bit>
#include <climits>
#include <compare>
#include <cstdint>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <map>
#include <numeric>
#include <optional>
#include <set>
#include <stdexcept>
#include <string>
#include <tuple>
#include <utility>
#include <vector>

#include <omp.h>

using Mask = std::uint64_t;

struct Mode {
    int x;
    int y;
    int z;

    auto operator<=>(const Mode&) const = default;
};

struct Triad {
    std::array<Mode, 3> modes;
    std::array<int, 3> representative_indices;
    Mask mask;
};

struct PairRequirement {
    Mask mask;
    Mode left;
    Mode right;
};

struct Matrix {
    std::array<Mode, 3> rows;
};

struct Plane {
    Mode normal;
    int level;

    auto operator<=>(const Plane&) const = default;
};

struct GenericPair {
    Mode output;
    Mode left;
    Mode right;
    Mode normal;
};

constexpr Mode ZERO{0, 0, 0};
constexpr int REPRESENTATIVE_COUNT = 62;
constexpr int OUTPUT_WIDTH = 9;
constexpr int OUTPUT_OFFSET = 4;
constexpr int OUTPUT_COUNT = OUTPUT_WIDTH * OUTPUT_WIDTH * OUTPUT_WIDTH;
constexpr int MAX_THREADS = 28;
static_assert(CHAR_BIT == 8);
static_assert(sizeof(Mask) * CHAR_BIT == 64);
static_assert(REPRESENTATIVE_COUNT < 64);

Mode add(Mode left, Mode right) {
    return {left.x + right.x, left.y + right.y, left.z + right.z};
}

Mode subtract(Mode left, Mode right) {
    return {left.x - right.x, left.y - right.y, left.z - right.z};
}

Mode negate(Mode mode) {
    return {-mode.x, -mode.y, -mode.z};
}

int dot(Mode left, Mode right) {
    return left.x * right.x + left.y * right.y + left.z * right.z;
}

Mode cross(Mode left, Mode right) {
    return {
        left.y * right.z - left.z * right.y,
        left.z * right.x - left.x * right.z,
        left.x * right.y - left.y * right.x,
    };
}

int norm_squared(Mode mode) {
    return dot(mode, mode);
}

bool is_zero(Mode mode) {
    return mode == ZERO;
}

bool is_representative(Mode mode) {
    if (mode.x != 0) {
        return mode.x > 0;
    }
    if (mode.y != 0) {
        return mode.y > 0;
    }
    return mode.z > 0;
}

Mode canonical(Mode mode) {
    return is_representative(mode) ? mode : negate(mode);
}

Mode primitive(Mode mode, bool preserve_sign = false) {
    int common = std::gcd(std::gcd(std::abs(mode.x), std::abs(mode.y)), std::abs(mode.z));
    Mode result{mode.x / common, mode.y / common, mode.z / common};
    if (!preserve_sign && !is_representative(result)) {
        result = negate(result);
    }
    return result;
}

int determinant(Mode first, Mode second, Mode third) {
    return dot(first, cross(second, third));
}

int max_abs(Mode mode) {
    return std::max({std::abs(mode.x), std::abs(mode.y), std::abs(mode.z)});
}

int output_index(Mode mode) {
    if (max_abs(mode) > OUTPUT_OFFSET) {
        throw std::runtime_error("output outside B4");
    }
    return (mode.x + OUTPUT_OFFSET) * OUTPUT_WIDTH * OUTPUT_WIDTH
        + (mode.y + OUTPUT_OFFSET) * OUTPUT_WIDTH + mode.z + OUTPUT_OFFSET;
}

std::vector<Mode> representatives() {
    std::vector<Mode> result;
    for (int x = -2; x <= 2; ++x) {
        for (int y = -2; y <= 2; ++y) {
            for (int z = -2; z <= 2; ++z) {
                Mode mode{x, y, z};
                if (!is_zero(mode) && is_representative(mode)) {
                    result.push_back(mode);
                }
            }
        }
    }
    if (result.size() != REPRESENTATIVE_COUNT) {
        throw std::runtime_error("wrong B2 representative count");
    }
    return result;
}

std::map<Mode, int> representative_lookup(const std::vector<Mode>& reps) {
    std::map<Mode, int> result;
    for (int index = 0; index < static_cast<int>(reps.size()); ++index) {
        result[reps[index]] = index;
    }
    return result;
}

std::vector<Mode> ambient_signed_modes(const std::vector<Mode>& reps) {
    std::vector<Mode> result;
    result.reserve(2 * reps.size());
    for (Mode mode : reps) {
        result.push_back(mode);
        result.push_back(negate(mode));
    }
    std::sort(result.begin(), result.end());
    return result;
}

std::vector<Triad> ambient_triads(
    const std::vector<Mode>& reps,
    const std::map<Mode, int>& rep_lookup
) {
    std::vector<Mode> signed_modes = ambient_signed_modes(reps);
    std::set<Mode> signed_set(signed_modes.begin(), signed_modes.end());
    std::set<std::array<Mode, 3>> triad_set;
    for (std::size_t left_index = 0; left_index < signed_modes.size(); ++left_index) {
        for (std::size_t right_index = left_index + 1; right_index < signed_modes.size(); ++right_index) {
            Mode left = signed_modes[left_index];
            Mode right = signed_modes[right_index];
            Mode third = negate(add(left, right));
            if (!signed_set.contains(third) || is_zero(cross(left, right))) {
                continue;
            }
            std::array<Mode, 3> row{left, right, third};
            std::sort(row.begin(), row.end());
            if (row[0] == row[1] || row[1] == row[2]) {
                continue;
            }
            std::array<Mode, 3> conjugate{negate(row[0]), negate(row[1]), negate(row[2])};
            std::sort(conjugate.begin(), conjugate.end());
            triad_set.insert(std::min(row, conjugate));
        }
    }
    std::vector<Triad> result;
    for (const auto& modes : triad_set) {
        std::array<int, 3> indices{
            rep_lookup.at(canonical(modes[0])),
            rep_lookup.at(canonical(modes[1])),
            rep_lookup.at(canonical(modes[2])),
        };
        std::sort(indices.begin(), indices.end());
        if (indices[0] == indices[1] || indices[1] == indices[2]) {
            throw std::runtime_error("triad reuses a representative");
        }
        Mask mask = (Mask{1} << indices[0]) | (Mask{1} << indices[1]) | (Mask{1} << indices[2]);
        result.push_back({modes, indices, mask});
    }
    if (result.size() != 534) {
        throw std::runtime_error("wrong ambient triad count");
    }
    return result;
}

std::array<std::vector<PairRequirement>, OUTPUT_COUNT> pair_requirements(
    const std::vector<Mode>& reps,
    const std::map<Mode, int>& rep_lookup
) {
    std::array<std::vector<PairRequirement>, OUTPUT_COUNT> result;
    std::vector<Mode> signed_modes = ambient_signed_modes(reps);
    for (std::size_t left_index = 0; left_index < signed_modes.size(); ++left_index) {
        for (std::size_t right_index = left_index; right_index < signed_modes.size(); ++right_index) {
            Mode left = signed_modes[left_index];
            Mode right = signed_modes[right_index];
            int left_rep = rep_lookup.at(canonical(left));
            int right_rep = rep_lookup.at(canonical(right));
            Mask mask = (Mask{1} << left_rep) | (Mask{1} << right_rep);
            result[output_index(add(left, right))].push_back({mask, left, right});
        }
    }
    return result;
}

std::array<int, 8> decode_support(Mask mask) {
    std::array<int, 8> result{};
    int count = 0;
    while (mask != 0) {
        Mask bit = mask & (~mask + 1);
        if (count >= 8) {
            throw std::runtime_error("support too large");
        }
        result[count++] = std::countr_zero(bit);
        mask ^= bit;
    }
    if (count != 8) {
        throw std::runtime_error("support does not have eight representatives");
    }
    return result;
}

bool signed_contains(Mode mode, Mask support, const std::map<Mode, int>& rep_lookup) {
    if (is_zero(mode) || max_abs(mode) > 2) {
        return false;
    }
    auto found = rep_lookup.find(canonical(mode));
    return found != rep_lookup.end() && (support & (Mask{1} << found->second)) != 0;
}

int representation_count(
    Mode output,
    Mask support,
    const std::array<std::vector<PairRequirement>, OUTPUT_COUNT>& requirements
) {
    int count = 0;
    for (const PairRequirement& requirement : requirements[output_index(output)]) {
        if ((requirement.mask & support) == requirement.mask) {
            ++count;
        }
    }
    return count;
}

bool triad_survives(
    const Triad& triad,
    Mask support,
    const std::map<Mode, int>& rep_lookup,
    const std::array<std::vector<PairRequirement>, OUTPUT_COUNT>& requirements
) {
    std::set<int> shells;
    for (Mode mode : triad.modes) {
        shells.insert(norm_squared(mode));
    }
    if (shells.size() == 1) {
        return false;
    }
    for (int index = 0; index < 3; ++index) {
        Mode left = triad.modes[index];
        Mode right = triad.modes[(index + 1) % 3];
        Mode difference = subtract(left, right);
        if (signed_contains(difference, support, rep_lookup)) {
            continue;
        }
        std::set<int> lengths{
            norm_squared(left), norm_squared(right), norm_squared(difference)
        };
        if (lengths.size() == 3 && representation_count(difference, support, requirements) == 1) {
            return false;
        }
    }
    return true;
}

std::array<int, REPRESENTATIVE_COUNT * REPRESENTATIVE_COUNT * REPRESENTATIVE_COUNT> triad_index_table(
    const std::vector<Triad>& triads
) {
    std::array<int, REPRESENTATIVE_COUNT * REPRESENTATIVE_COUNT * REPRESENTATIVE_COUNT> result;
    result.fill(-1);
    for (int index = 0; index < static_cast<int>(triads.size()); ++index) {
        auto reps = triads[index].representative_indices;
        int key = (reps[0] * REPRESENTATIVE_COUNT + reps[1]) * REPRESENTATIVE_COUNT + reps[2];
        if (result[key] != -1) {
            throw std::runtime_error("duplicate representative triad");
        }
        result[key] = index;
    }
    return result;
}

std::vector<int> active_triad_indices(
    const std::array<int, 8>& support_indices,
    const std::array<int, REPRESENTATIVE_COUNT * REPRESENTATIVE_COUNT * REPRESENTATIVE_COUNT>& table
) {
    std::vector<int> result;
    for (int first = 0; first < 6; ++first) {
        for (int second = first + 1; second < 7; ++second) {
            for (int third = second + 1; third < 8; ++third) {
                int a = support_indices[first];
                int b = support_indices[second];
                int c = support_indices[third];
                int index = table[(a * REPRESENTATIVE_COUNT + b) * REPRESENTATIVE_COUNT + c];
                if (index >= 0) {
                    result.push_back(index);
                }
            }
        }
    }
    return result;
}

bool has_active_triad(
    const std::array<int, 8>& support_indices,
    const std::array<int, REPRESENTATIVE_COUNT * REPRESENTATIVE_COUNT * REPRESENTATIVE_COUNT>& table
) {
    for (int first = 0; first < 6; ++first) {
        for (int second = first + 1; second < 7; ++second) {
            for (int third = second + 1; third < 8; ++third) {
                int a = support_indices[first];
                int b = support_indices[second];
                int c = support_indices[third];
                if (table[(a * REPRESENTATIVE_COUNT + b) * REPRESENTATIVE_COUNT + c] >= 0) {
                    return true;
                }
            }
        }
    }
    return false;
}

int parity_code(Mode mode) {
    return (std::abs(mode.x) % 2) * 4 + (std::abs(mode.y) % 2) * 2 + std::abs(mode.z) % 2;
}

bool mixed_parity(const std::array<int, 8>& indices, const std::vector<Mode>& reps) {
    int seen = 0;
    for (int index : indices) {
        seen |= 1 << parity_code(reps[index]);
    }
    return std::popcount(static_cast<unsigned>(seen)) >= 2 && seen != 1;
}

std::vector<Matrix> proper_rotations() {
    std::vector<Matrix> result;
    std::array<int, 3> permutation{0, 1, 2};
    do {
        for (int sx : {-1, 1}) {
            for (int sy : {-1, 1}) {
                for (int sz : {-1, 1}) {
                    std::array<int, 3> signs{sx, sy, sz};
                    Matrix matrix{};
                    for (int row = 0; row < 3; ++row) {
                        std::array<int, 3> values{0, 0, 0};
                        values[permutation[row]] = signs[row];
                        matrix.rows[row] = {values[0], values[1], values[2]};
                    }
                    if (determinant(matrix.rows[0], matrix.rows[1], matrix.rows[2]) == 1) {
                        result.push_back(matrix);
                    }
                }
            }
        }
    } while (std::next_permutation(permutation.begin(), permutation.end()));
    if (result.size() != 24) {
        throw std::runtime_error("wrong rotation count");
    }
    return result;
}

Mode rotate(const Matrix& matrix, Mode mode) {
    return {dot(matrix.rows[0], mode), dot(matrix.rows[1], mode), dot(matrix.rows[2], mode)};
}

std::array<std::array<int, REPRESENTATIVE_COUNT>, 24> rotation_indices(
    const std::vector<Mode>& reps,
    const std::map<Mode, int>& rep_lookup
) {
    std::array<std::array<int, REPRESENTATIVE_COUNT>, 24> result{};
    std::vector<Matrix> rotations = proper_rotations();
    for (int rotation = 0; rotation < 24; ++rotation) {
        for (int index = 0; index < REPRESENTATIVE_COUNT; ++index) {
            result[rotation][index] = rep_lookup.at(canonical(rotate(rotations[rotation], reps[index])));
        }
    }
    return result;
}

Mask rotate_mask(
    Mask support,
    int rotation,
    const std::array<std::array<int, REPRESENTATIVE_COUNT>, 24>& rotated_indices
) {
    Mask result = 0;
    while (support != 0) {
        Mask bit = support & (~support + 1);
        int index = std::countr_zero(bit);
        result |= Mask{1} << rotated_indices[rotation][index];
        support ^= bit;
    }
    return result;
}

Mask canonical_mask(
    Mask support,
    const std::array<std::array<int, REPRESENTATIVE_COUNT>, 24>& rotated_indices
) {
    Mask result = support;
    for (int rotation = 0; rotation < 24; ++rotation) {
        result = std::min(result, rotate_mask(support, rotation, rotated_indices));
    }
    return result;
}

int orbit_size(
    Mask support,
    const std::array<std::array<int, REPRESENTATIVE_COUNT>, 24>& rotated_indices
) {
    std::array<Mask, 24> images{};
    for (int rotation = 0; rotation < 24; ++rotation) {
        images[rotation] = rotate_mask(support, rotation, rotated_indices);
    }
    std::sort(images.begin(), images.end());
    return static_cast<int>(std::unique(images.begin(), images.end()) - images.begin());
}

std::vector<Mode> signed_modes_for_support(
    Mask support,
    const std::vector<Mode>& reps
) {
    std::vector<Mode> result;
    while (support != 0) {
        Mask bit = support & (~support + 1);
        Mode mode = reps[std::countr_zero(bit)];
        result.push_back(mode);
        result.push_back(negate(mode));
        support ^= bit;
    }
    std::sort(result.begin(), result.end());
    return result;
}

std::vector<GenericPair> generic_pairs(
    Mask support,
    const std::array<std::vector<PairRequirement>, OUTPUT_COUNT>& requirements,
    const std::map<Mode, int>& rep_lookup
) {
    std::vector<GenericPair> result;
    for (const auto& output_requirements : requirements) {
        const PairRequirement* unique = nullptr;
        int count = 0;
        for (const PairRequirement& requirement : output_requirements) {
            if ((requirement.mask & support) == requirement.mask) {
                unique = &requirement;
                ++count;
                if (count > 1) {
                    break;
                }
            }
        }
        if (count != 1) {
            continue;
        }
        Mode output = add(unique->left, unique->right);
        if (is_zero(output) || signed_contains(output, support, rep_lookup)) {
            continue;
        }
        if (is_zero(cross(unique->left, unique->right))) {
            continue;
        }
        std::set<int> lengths{
            norm_squared(unique->left), norm_squared(unique->right), norm_squared(output)
        };
        if (lengths.size() != 3) {
            continue;
        }
        Mode normal = primitive(cross(canonical(unique->left), canonical(unique->right)));
        result.push_back({output, unique->left, unique->right, normal});
    }
    std::sort(result.begin(), result.end(), [](const GenericPair& left, const GenericPair& right) {
        return std::tie(left.output, left.left, left.right)
            < std::tie(right.output, right.left, right.right);
    });
    return result;
}

int support_rank(Mask support, const std::vector<Mode>& reps) {
    std::array<int, 8> indices = decode_support(support);
    Mode first = reps[indices[0]];
    bool rank_one = true;
    for (int index = 1; index < 8; ++index) {
        rank_one = rank_one && is_zero(cross(first, reps[indices[index]]));
    }
    if (rank_one) {
        return 1;
    }
    for (int a = 0; a < 6; ++a) {
        for (int b = a + 1; b < 7; ++b) {
            for (int c = b + 1; c < 8; ++c) {
                if (determinant(reps[indices[a]], reps[indices[b]], reps[indices[c]]) != 0) {
                    return 3;
                }
            }
        }
    }
    return 2;
}

enum class PlanarityReason {
    Conflict,
    AllTriadsZero,
    Unresolved,
};

PlanarityReason planarity_reason(
    Mask support,
    const std::map<Mode, int>& rep_lookup,
    const std::vector<Triad>& triads,
    const std::array<int, REPRESENTATIVE_COUNT * REPRESENTATIVE_COUNT * REPRESENTATIVE_COUNT>& triad_table,
    const std::array<std::vector<PairRequirement>, OUTPUT_COUNT>& requirements,
    std::vector<GenericPair>* generic_output = nullptr
) {
    std::array<std::optional<Mode>, REPRESENTATIVE_COUNT> labels{};
    std::vector<GenericPair> pairs = generic_pairs(support, requirements, rep_lookup);
    if (generic_output != nullptr) {
        *generic_output = pairs;
    }
    for (const GenericPair& pair : pairs) {
        for (Mode endpoint : {pair.left, pair.right}) {
            int index = rep_lookup.at(canonical(endpoint));
            if (labels[index].has_value() && labels[index].value() != pair.normal) {
                return PlanarityReason::Conflict;
            }
            labels[index] = pair.normal;
        }
    }
    std::array<int, 8> indices = decode_support(support);
    for (int triad_index : active_triad_indices(indices, triad_table)) {
        const Triad& triad = triads[triad_index];
        std::set<int> shells;
        for (Mode mode : triad.modes) {
            shells.insert(norm_squared(mode));
        }
        if (shells.size() == 1) {
            continue;
        }
        Mode normal = primitive(cross(triad.modes[0], triad.modes[1]));
        int forced = 0;
        for (int rep_index : triad.representative_indices) {
            forced += labels[rep_index].has_value() && labels[rep_index].value() == normal;
        }
        if (forced < 2) {
            return PlanarityReason::Unresolved;
        }
    }
    return PlanarityReason::AllTriadsZero;
}

std::vector<Plane> supporting_planes(const std::vector<Mode>& points) {
    std::set<Plane> result;
    for (int a = 0; a < static_cast<int>(points.size()) - 2; ++a) {
        for (int b = a + 1; b < static_cast<int>(points.size()) - 1; ++b) {
            for (int c = b + 1; c < static_cast<int>(points.size()); ++c) {
                Mode normal = cross(subtract(points[b], points[a]), subtract(points[c], points[a]));
                if (is_zero(normal)) {
                    continue;
                }
                int level = dot(normal, points[a]);
                bool all_nonpositive = true;
                bool all_nonnegative = true;
                for (Mode point : points) {
                    int offset = dot(normal, point) - level;
                    all_nonpositive = all_nonpositive && offset <= 0;
                    all_nonnegative = all_nonnegative && offset >= 0;
                }
                if (!all_nonpositive && !all_nonnegative) {
                    continue;
                }
                if (all_nonnegative) {
                    normal = negate(normal);
                    level = -level;
                }
                int common = std::gcd(
                    std::gcd(std::gcd(std::abs(normal.x), std::abs(normal.y)), std::abs(normal.z)),
                    std::abs(level)
                );
                result.insert({{normal.x / common, normal.y / common, normal.z / common}, level / common});
            }
        }
    }
    return std::vector<Plane>(result.begin(), result.end());
}

bool populated_edge_kill(
    Mask support,
    const std::vector<Mode>& reps,
    const std::vector<GenericPair>& pairs
) {
    if (support_rank(support, reps) != 3) {
        return false;
    }
    std::vector<Mode> points = signed_modes_for_support(support, reps);
    std::vector<Plane> planes = supporting_planes(points);
    std::set<std::pair<Mode, Mode>> generic_endpoints;
    for (const GenericPair& pair : pairs) {
        generic_endpoints.insert(std::minmax(pair.left, pair.right));
    }
    std::map<Mode, std::map<Mode, Mode>> rays;
    for (int left_index = 0; left_index < static_cast<int>(points.size()) - 1; ++left_index) {
        for (int right_index = left_index + 1; right_index < static_cast<int>(points.size()); ++right_index) {
            Mode left = points[left_index];
            Mode right = points[right_index];
            std::vector<Mode> normals;
            for (const Plane& plane : planes) {
                if (dot(plane.normal, left) == plane.level && dot(plane.normal, right) == plane.level) {
                    normals.push_back(plane.normal);
                }
            }
            bool edge = false;
            for (int a = 0; a < static_cast<int>(normals.size()) - 1 && !edge; ++a) {
                for (int b = a + 1; b < static_cast<int>(normals.size()); ++b) {
                    edge = edge || !is_zero(cross(normals[a], normals[b]));
                }
            }
            if (!edge) {
                continue;
            }
            for (auto [start, end] : {std::pair{left, right}, std::pair{right, left}}) {
                Mode direction = primitive(subtract(end, start), true);
                auto& by_direction = rays[start];
                auto found = by_direction.find(direction);
                if (found == by_direction.end()
                    || norm_squared(subtract(end, start)) < norm_squared(subtract(found->second, start))) {
                    by_direction[direction] = end;
                }
            }
        }
    }
    for (const auto& [vertex, by_direction] : rays) {
        std::vector<Mode> eligible;
        for (const auto& [direction, endpoint] : by_direction) {
            (void)direction;
            if (generic_endpoints.contains(std::minmax(vertex, endpoint))) {
                eligible.push_back(endpoint);
            }
        }
        for (int a = 0; a < static_cast<int>(eligible.size()) - 1; ++a) {
            for (int b = a + 1; b < static_cast<int>(eligible.size()); ++b) {
                if (determinant(vertex, eligible[a], eligible[b]) != 0) {
                    return true;
                }
            }
        }
    }
    return false;
}

std::string mode_json(Mode mode) {
    return "[" + std::to_string(mode.x) + "," + std::to_string(mode.y) + ","
        + std::to_string(mode.z) + "]";
}

std::uint64_t sum_counts(const std::vector<std::uint64_t>& values) {
    return std::accumulate(values.begin(), values.end(), std::uint64_t{0});
}

void verify(int requested_threads, const std::string& frontier_path) {
    if (requested_threads < 1 || requested_threads > MAX_THREADS) {
        throw std::runtime_error("thread count must be between one and 28");
    }
    omp_set_dynamic(0);
    omp_set_num_threads(requested_threads);

    const std::vector<Mode> reps = representatives();
    const auto lookup = representative_lookup(reps);
    const std::vector<Triad> triads = ambient_triads(reps, lookup);
    const auto triad_table = triad_index_table(triads);
    const auto requirements = pair_requirements(reps, lookup);
    const auto rotated_indices = rotation_indices(reps, lookup);

    std::vector<std::uint64_t> total_counts(requested_threads, 0);
    std::vector<std::uint64_t> triad_counts(requested_threads, 0);
    std::vector<std::uint64_t> no_triad_counts(requested_threads, 0);
    std::vector<std::uint64_t> all_even_triad_counts(requested_threads, 0);
    std::vector<std::uint64_t> single_nonzero_parity_counts(requested_threads, 0);
    std::vector<std::uint64_t> triad_rejected_counts(requested_threads, 0);
    std::vector<std::vector<Mask>> thread_survivors(requested_threads);

#pragma omp parallel
    {
        const int thread = omp_get_thread_num();
        std::vector<Mask>& survivors = thread_survivors[thread];
        survivors.reserve(2'000'000);
#pragma omp for schedule(dynamic, 1)
        for (int a = 0; a < REPRESENTATIVE_COUNT - 7; ++a) {
            for (int b = a + 1; b < REPRESENTATIVE_COUNT - 6; ++b) {
                for (int c = b + 1; c < REPRESENTATIVE_COUNT - 5; ++c) {
                    for (int d = c + 1; d < REPRESENTATIVE_COUNT - 4; ++d) {
                        for (int e = d + 1; e < REPRESENTATIVE_COUNT - 3; ++e) {
                            for (int f = e + 1; f < REPRESENTATIVE_COUNT - 2; ++f) {
                                for (int g = f + 1; g < REPRESENTATIVE_COUNT - 1; ++g) {
                                    for (int h = g + 1; h < REPRESENTATIVE_COUNT; ++h) {
                                        const std::array<int, 8> indices{
                                            a, b, c, d, e, f, g, h
                                        };
                                        ++total_counts[thread];
                                        const std::vector<int> active =
                                            active_triad_indices(indices, triad_table);
                                        if (active.empty()) {
                                            ++no_triad_counts[thread];
                                            continue;
                                        }
                                        ++triad_counts[thread];

                                        Mask support = 0;
                                        bool all_even = true;
                                        for (int index : indices) {
                                            support |= Mask{1} << index;
                                            all_even =
                                                all_even && parity_code(reps[index]) == 0;
                                        }
                                        all_even_triad_counts[thread] += all_even;
                                        if (!mixed_parity(indices, reps)) {
                                            single_nonzero_parity_counts[thread] += !all_even;
                                            continue;
                                        }

                                        bool survives = false;
                                        for (int triad_index : active) {
                                            if (triad_survives(
                                                    triads[triad_index],
                                                    support,
                                                    lookup,
                                                    requirements
                                                )) {
                                                survives = true;
                                                break;
                                            }
                                        }
                                        if (!survives) {
                                            ++triad_rejected_counts[thread];
                                            continue;
                                        }
                                        survivors.push_back(support);
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
    }

    const std::uint64_t raw_survivor_count = std::accumulate(
        thread_survivors.begin(),
        thread_survivors.end(),
        std::uint64_t{0},
        [](std::uint64_t total, const std::vector<Mask>& values) {
            return total + values.size();
        }
    );
    std::vector<Mask> canonical_survivors;
    canonical_survivors.reserve(raw_survivor_count);
    for (std::vector<Mask>& values : thread_survivors) {
        canonical_survivors.insert(
            canonical_survivors.end(), values.begin(), values.end()
        );
        std::vector<Mask>().swap(values);
    }
    std::vector<std::vector<Mask>>().swap(thread_survivors);

#pragma omp parallel for schedule(static)
    for (
        std::int64_t index = 0;
        index < static_cast<std::int64_t>(canonical_survivors.size());
        ++index
    ) {
        canonical_survivors[index] =
            canonical_mask(canonical_survivors[index], rotated_indices);
    }
    std::sort(canonical_survivors.begin(), canonical_survivors.end());

    std::vector<std::pair<Mask, int>> orbits;
    orbits.reserve(canonical_survivors.size() / 20);
    for (std::size_t begin = 0; begin < canonical_survivors.size();) {
        std::size_t end = begin + 1;
        while (
            end < canonical_survivors.size()
            && canonical_survivors[end] == canonical_survivors[begin]
        ) {
            ++end;
        }
        const std::size_t member_count = end - begin;
        if (member_count > 24) {
            throw std::runtime_error("proper-cube orbit has more than 24 members");
        }
        orbits.emplace_back(
            canonical_survivors[begin], static_cast<int>(member_count)
        );
        begin = end;
    }
    std::vector<Mask>().swap(canonical_survivors);

    std::vector<std::uint64_t> conflict_counts(requested_threads, 0);
    std::vector<std::uint64_t> triads_zero_counts(requested_threads, 0);
    std::vector<std::uint64_t> unresolved_counts(requested_threads, 0);
    std::vector<std::uint64_t> populated_edge_counts(requested_threads, 0);
    std::vector<std::uint64_t> orbit_mismatch_counts(requested_threads, 0);
    std::vector<std::array<std::uint64_t, 4>> rank_counts(requested_threads);
    std::vector<std::array<std::uint64_t, 25>> orbit_size_counts(requested_threads);
    std::vector<std::vector<Mask>> thread_unresolved(requested_threads);

#pragma omp parallel
    {
        const int thread = omp_get_thread_num();
#pragma omp for schedule(dynamic, 64)
        for (
            std::int64_t orbit_index = 0;
            orbit_index < static_cast<std::int64_t>(orbits.size());
            ++orbit_index
        ) {
            const Mask support = orbits[orbit_index].first;
            const int member_count = orbits[orbit_index].second;
            const int actual_orbit_size = orbit_size(support, rotated_indices);
            if (member_count != actual_orbit_size) {
                ++orbit_mismatch_counts[thread];
                continue;
            }
            ++orbit_size_counts[thread][actual_orbit_size];

            const int rank = support_rank(support, reps);
            ++rank_counts[thread][rank];

            std::vector<GenericPair> pairs;
            const PlanarityReason reason = planarity_reason(
                support,
                lookup,
                triads,
                triad_table,
                requirements,
                &pairs
            );
            if (reason == PlanarityReason::Conflict) {
                ++conflict_counts[thread];
                populated_edge_counts[thread] +=
                    populated_edge_kill(support, reps, pairs);
            } else if (reason == PlanarityReason::AllTriadsZero) {
                ++triads_zero_counts[thread];
            } else {
                ++unresolved_counts[thread];
                thread_unresolved[thread].push_back(support);
            }
        }
    }

    std::vector<Mask> unresolved;
    for (std::vector<Mask>& values : thread_unresolved) {
        unresolved.insert(unresolved.end(), values.begin(), values.end());
    }
    std::sort(unresolved.begin(), unresolved.end());
    if (sum_counts(orbit_mismatch_counts) != 0) {
        throw std::runtime_error("orbit member count mismatch");
    }

    std::array<std::uint64_t, 4> total_rank{};
    std::array<std::uint64_t, 25> total_orbit_sizes{};
    for (int thread = 0; thread < requested_threads; ++thread) {
        for (int rank = 0; rank < 4; ++rank) {
            total_rank[rank] += rank_counts[thread][rank];
        }
        for (int orbit_size_value = 0; orbit_size_value < 25; ++orbit_size_value) {
            total_orbit_sizes[orbit_size_value] +=
                orbit_size_counts[thread][orbit_size_value];
        }
    }
    std::uint64_t weighted_orbit_count = 0;
    for (int orbit_size_value = 0; orbit_size_value < 25; ++orbit_size_value) {
        weighted_orbit_count +=
            orbit_size_value * total_orbit_sizes[orbit_size_value];
    }
    if (weighted_orbit_count != raw_survivor_count) {
        throw std::runtime_error("weighted orbit identity failed");
    }

    std::ofstream frontier(frontier_path);
    if (!frontier) {
        throw std::runtime_error("failed to open frontier output");
    }
    for (Mask support : unresolved) {
        const std::array<int, 8> indices = decode_support(support);
        const std::vector<int> active =
            active_triad_indices(indices, triad_table);
        const std::vector<GenericPair> pairs =
            generic_pairs(support, requirements, lookup);
        std::set<Mode> absent;
        const std::vector<Mode> signed_modes =
            signed_modes_for_support(support, reps);
        for (Mode left : signed_modes) {
            for (Mode right : signed_modes) {
                const Mode target = negate(add(left, right));
                if (
                    !is_zero(target)
                    && !signed_contains(target, support, lookup)
                ) {
                    absent.insert(target);
                }
            }
        }

        frontier << "{\"mask\":" << support << ",\"support\":[";
        for (int index = 0; index < 8; ++index) {
            if (index != 0) {
                frontier << ',';
            }
            frontier << mode_json(reps[indices[index]]);
        }
        const int support_orbit_size = orbit_size(support, rotated_indices);
        frontier
            << "],\"orbit_size\":" << support_orbit_size
            << ",\"stabilizer_size\":" << 24 / support_orbit_size
            << ",\"support_rank\":" << support_rank(support, reps)
            << ",\"active_triad_count\":" << active.size()
            << ",\"generic_unique_signed_block_count\":" << pairs.size()
            << ",\"positive_absent_modes\":[";

        bool first_absent = true;
        for (Mode mode : absent) {
            if (!is_representative(mode)) {
                continue;
            }
            if (!first_absent) {
                frontier << ',';
            }
            first_absent = false;
            frontier << mode_json(mode);
        }
        frontier << "],\"generic_unique_blocks\":[";
        for (std::size_t index = 0; index < pairs.size(); ++index) {
            if (index != 0) {
                frontier << ',';
            }
            const GenericPair& pair = pairs[index];
            frontier
                << "{\"output\":" << mode_json(pair.output)
                << ",\"left\":" << mode_json(pair.left)
                << ",\"right\":" << mode_json(pair.right)
                << ",\"normal\":" << mode_json(pair.normal) << '}';
        }
        frontier << "]}\n";
    }
    if (!frontier) {
        throw std::runtime_error("failed to write frontier output");
    }

    std::cout
        << "{\"representatives\":" << reps.size()
        << ",\"ambient_triads\":" << triads.size()
        << ",\"total_supports\":" << sum_counts(total_counts)
        << ",\"no_triad\":" << sum_counts(no_triad_counts)
        << ",\"triad_containing\":" << sum_counts(triad_counts)
        << ",\"all_even_triad\":" << sum_counts(all_even_triad_counts)
        << ",\"single_nonzero_parity\":"
        << sum_counts(single_nonzero_parity_counts)
        << ",\"first_filter_killed\":" << sum_counts(triad_rejected_counts)
        << ",\"raw_survivors\":" << raw_survivor_count
        << ",\"orbits\":" << orbits.size()
        << ",\"orbit_size_3\":" << total_orbit_sizes[3]
        << ",\"orbit_size_6\":" << total_orbit_sizes[6]
        << ",\"orbit_size_12\":" << total_orbit_sizes[12]
        << ",\"orbit_size_24\":" << total_orbit_sizes[24]
        << ",\"rank_1\":" << total_rank[1]
        << ",\"rank_2\":" << total_rank[2]
        << ",\"rank_3\":" << total_rank[3]
        << ",\"planarity_conflict\":" << sum_counts(conflict_counts)
        << ",\"all_active_triads_zero\":" << sum_counts(triads_zero_counts)
        << ",\"unresolved\":" << sum_counts(unresolved_counts)
        << ",\"populated_edge_conflict\":" << sum_counts(populated_edge_counts)
        << ",\"frontier_records\":" << unresolved.size() << "}\n";
}

int main(int argc, char** argv) {
    try {
        if (argc != 4 || std::string(argv[1]) != "verify") {
            throw std::runtime_error("usage: verify THREADS FRONTIER");
        }
        verify(std::stoi(argv[2]), argv[3]);
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
    return 0;
}
