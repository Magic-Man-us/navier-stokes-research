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
#include <unordered_map>
#include <utility>
#include <vector>

#ifdef _OPENMP
#include <omp.h>
#endif

struct Mode {
    int x;
    int y;
    int z;
    auto operator<=>(const Mode&) const = default;
};

using Mask = std::uint64_t;

struct Triad {
    bool active = false;
    Mode a{};
    Mode b{};
    Mode c{};
};

struct PairRequirement {
    Mask mask;
    Mode left;
    Mode right;
};

struct GenericPair {
    Mode output;
    Mode left;
    Mode right;
    Mode normal;
};

struct Plane {
    Mode normal;
    int level;
    auto operator<=>(const Plane&) const = default;
};

constexpr int REP_COUNT = 62;
constexpr int MODE_RANGE = 9;
constexpr int MODE_COUNT = MODE_RANGE * MODE_RANGE * MODE_RANGE;
constexpr int TRIPLE_COUNT = REP_COUNT * REP_COUNT * REP_COUNT;
constexpr int MAX_THREADS = 28;
static_assert(CHAR_BIT == 8);
static_assert(sizeof(Mask) * CHAR_BIT == 64);
static_assert(REP_COUNT < 64);

Mode add(Mode a, Mode b) { return {a.x + b.x, a.y + b.y, a.z + b.z}; }
Mode sub(Mode a, Mode b) { return {a.x - b.x, a.y - b.y, a.z - b.z}; }
Mode neg(Mode a) { return {-a.x, -a.y, -a.z}; }
Mode scale(Mode a, int s) { return {s * a.x, s * a.y, s * a.z}; }
int dot(Mode a, Mode b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
int norm2(Mode a) { return dot(a, a); }
Mode cross(Mode a, Mode b) {
    return {
        a.y * b.z - a.z * b.y,
        a.z * b.x - a.x * b.z,
        a.x * b.y - a.y * b.x,
    };
}
bool zero(Mode a) { return a.x == 0 && a.y == 0 && a.z == 0; }

bool positive(Mode a) {
    if (a.x != 0) return a.x > 0;
    if (a.y != 0) return a.y > 0;
    return a.z > 0;
}

Mode canonical(Mode a) { return positive(a) ? a : neg(a); }

int mode_code(Mode a) {
    if (a.x < -4 || a.x > 4 || a.y < -4 || a.y > 4 || a.z < -4 || a.z > 4) {
        throw std::runtime_error("mode outside sum range");
    }
    return ((a.x + 4) * MODE_RANGE + (a.y + 4)) * MODE_RANGE + (a.z + 4);
}

std::vector<Mode> representatives() {
    std::vector<Mode> result;
    for (int x = -2; x <= 2; ++x) {
        for (int y = -2; y <= 2; ++y) {
            for (int z = -2; z <= 2; ++z) {
                Mode mode{x, y, z};
                if (!zero(mode) && positive(mode)) result.push_back(mode);
            }
        }
    }
    if (result.size() != REP_COUNT) throw std::runtime_error("wrong representative count");
    return result;
}

int triple_key(int i, int j, int k) { return (i * REP_COUNT + j) * REP_COUNT + k; }

std::pair<std::vector<Triad>, int> triad_table(const std::vector<Mode>& reps) {
    std::vector<Triad> table(TRIPLE_COUNT);
    int count = 0;
    for (int i = 0; i < REP_COUNT; ++i) {
        for (int j = i + 1; j < REP_COUNT; ++j) {
            for (int k = j + 1; k < REP_COUNT; ++k) {
                int solutions = 0;
                Triad selected;
                for (int bits = 0; bits < 8; ++bits) {
                    Mode a = scale(reps[i], bits & 1 ? -1 : 1);
                    Mode b = scale(reps[j], bits & 2 ? -1 : 1);
                    Mode c = scale(reps[k], bits & 4 ? -1 : 1);
                    if (zero(add(add(a, b), c)) && !zero(cross(a, b))) {
                        ++solutions;
                        if (!selected.active) selected = {true, a, b, c};
                    }
                }
                if (solutions != 0 && solutions != 2) {
                    throw std::runtime_error("unexpected signed triad multiplicity");
                }
                if (solutions == 2) {
                    table[triple_key(i, j, k)] = selected;
                    ++count;
                }
            }
        }
    }
    return {std::move(table), count};
}

std::array<std::vector<PairRequirement>, MODE_COUNT> representation_masks(
    const std::vector<Mode>& reps,
    const std::array<int, MODE_COUNT>& rep_lookup
) {
    std::vector<Mode> signed_modes;
    signed_modes.reserve(2 * REP_COUNT);
    for (Mode mode : reps) {
        signed_modes.push_back(mode);
        signed_modes.push_back(neg(mode));
    }
    std::sort(signed_modes.begin(), signed_modes.end());
    std::array<std::vector<PairRequirement>, MODE_COUNT> result;
    for (std::size_t i = 0; i < signed_modes.size(); ++i) {
        for (std::size_t j = i; j < signed_modes.size(); ++j) {
            Mode left_rep = canonical(signed_modes[i]);
            Mode right_rep = canonical(signed_modes[j]);
            int left_index = rep_lookup[mode_code(left_rep)];
            int right_index = rep_lookup[mode_code(right_rep)];
            result[mode_code(add(signed_modes[i], signed_modes[j]))].push_back({
                (Mask{1} << left_index) | (Mask{1} << right_index),
                signed_modes[i],
                signed_modes[j],
            });
        }
    }
    return result;
}

bool support_contains(Mode mode, Mask support, const std::array<int, MODE_COUNT>& rep_lookup) {
    if (zero(mode) || std::abs(mode.x) > 2 || std::abs(mode.y) > 2 || std::abs(mode.z) > 2) {
        return false;
    }
    int index = rep_lookup[mode_code(canonical(mode))];
    return index >= 0 && (support & (Mask{1} << index));
}

bool triad_survives(
    const Triad& triad,
    Mask support,
    const std::array<int, MODE_COUNT>& rep_lookup,
    const std::array<std::vector<PairRequirement>, MODE_COUNT>& requirements
) {
    if (norm2(triad.a) == norm2(triad.b) && norm2(triad.b) == norm2(triad.c)) {
        return false;
    }
    std::array<std::pair<Mode, Mode>, 3> pairs{{
        {triad.a, triad.b}, {triad.b, triad.c}, {triad.c, triad.a}
    }};
    for (auto [left, right] : pairs) {
        Mode difference = sub(left, right);
        if (support_contains(difference, support, rep_lookup)) continue;
        int left_length = norm2(left);
        int right_length = norm2(right);
        int difference_length = norm2(difference);
        if (left_length == right_length || left_length == difference_length || right_length == difference_length) {
            continue;
        }
        int representations = 0;
        for (const PairRequirement& required : requirements[mode_code(difference)]) {
            representations += (required.mask & support) == required.mask;
        }
        if (representations == 1) return false;
    }
    return true;
}

int permutation_sign(const std::array<int, 3>& permutation) {
    int inversions = 0;
    for (int i = 0; i < 3; ++i) for (int j = i + 1; j < 3; ++j) {
        inversions += permutation[i] > permutation[j];
    }
    return inversions % 2 ? -1 : 1;
}

std::vector<std::pair<std::array<int, 3>, std::array<int, 3>>> rotations() {
    std::vector<std::pair<std::array<int, 3>, std::array<int, 3>>> result;
    std::array<int, 3> permutation{0, 1, 2};
    do {
        for (int sx : {-1, 1}) for (int sy : {-1, 1}) for (int sz : {-1, 1}) {
            std::array<int, 3> signs{sx, sy, sz};
            if (permutation_sign(permutation) * sx * sy * sz == 1) {
                result.push_back({permutation, signs});
            }
        }
    } while (std::next_permutation(permutation.begin(), permutation.end()));
    if (result.size() != 24) throw std::runtime_error("wrong rotation count");
    return result;
}

Mode rotate(Mode mode, const std::pair<std::array<int, 3>, std::array<int, 3>>& rotation) {
    std::array<int, 3> values{mode.x, mode.y, mode.z};
    return {
        rotation.second[0] * values[rotation.first[0]],
        rotation.second[1] * values[rotation.first[1]],
        rotation.second[2] * values[rotation.first[2]],
    };
}

std::array<std::array<int, REP_COUNT>, 24> rotation_indices(
    const std::vector<Mode>& reps,
    const std::array<int, MODE_COUNT>& rep_lookup
) {
    auto group = rotations();
    std::array<std::array<int, REP_COUNT>, 24> result{};
    for (int r = 0; r < 24; ++r) {
        for (int i = 0; i < REP_COUNT; ++i) {
            result[r][i] = rep_lookup[mode_code(canonical(rotate(reps[i], group[r])))];
        }
    }
    return result;
}

Mask canonical_mask(
    const std::array<int, 7>& indices,
    const std::array<std::array<int, REP_COUNT>, 24>& rotated
) {
    Mask best = ~Mask{0};
    for (int r = 0; r < 24; ++r) {
        Mask image = 0;
        for (int index : indices) image |= Mask{1} << rotated[r][index];
        best = std::min(best, image);
    }
    return best;
}

int parity_code(Mode mode) {
    return ((std::abs(mode.x) & 1) << 2) | ((std::abs(mode.y) & 1) << 1) | (std::abs(mode.z) & 1);
}

Mode primitive(Mode mode, bool preserve_sign = false) {
    int divisor = std::gcd(std::gcd(std::abs(mode.x), std::abs(mode.y)), std::abs(mode.z));
    if (divisor == 0) throw std::runtime_error("cannot normalize zero mode");
    Mode result{mode.x / divisor, mode.y / divisor, mode.z / divisor};
    return !preserve_sign && !positive(result) ? neg(result) : result;
}

int determinant(Mode first, Mode second, Mode third) {
    return dot(first, cross(second, third));
}

std::array<int, 7> decode_support(Mask support) {
    std::array<int, 7> result{};
    int count = 0;
    while (support != 0) {
        Mask bit = support & (~support + 1);
        if (count >= 7) throw std::runtime_error("support has more than seven modes");
        result[count] = std::countr_zero(bit);
        ++count;
        support ^= bit;
    }
    if (count != 7) throw std::runtime_error("support does not have seven modes");
    return result;
}

Mask rotate_mask(
    Mask support,
    int rotation,
    const std::array<std::array<int, REP_COUNT>, 24>& rotated
) {
    Mask result = 0;
    while (support != 0) {
        Mask bit = support & (~support + 1);
        int index = std::countr_zero(bit);
        result |= Mask{1} << rotated[rotation][index];
        support ^= bit;
    }
    return result;
}

int orbit_size(
    Mask support,
    const std::array<std::array<int, REP_COUNT>, 24>& rotated
) {
    std::array<Mask, 24> images{};
    for (int rotation = 0; rotation < 24; ++rotation) {
        images[rotation] = rotate_mask(support, rotation, rotated);
    }
    std::sort(images.begin(), images.end());
    return static_cast<int>(std::unique(images.begin(), images.end()) - images.begin());
}

std::vector<Mode> signed_modes_for_support(Mask support, const std::vector<Mode>& reps) {
    std::vector<Mode> result;
    result.reserve(14);
    while (support != 0) {
        Mask bit = support & (~support + 1);
        Mode mode = reps[std::countr_zero(bit)];
        result.push_back(mode);
        result.push_back(neg(mode));
        support ^= bit;
    }
    std::sort(result.begin(), result.end());
    return result;
}

std::vector<GenericPair> generic_pairs(
    Mask support,
    const std::array<std::vector<PairRequirement>, MODE_COUNT>& requirements,
    const std::array<int, MODE_COUNT>& rep_lookup
) {
    std::vector<GenericPair> result;
    for (const auto& output_requirements : requirements) {
        const PairRequirement* unique = nullptr;
        int count = 0;
        for (const PairRequirement& requirement : output_requirements) {
            if ((requirement.mask & support) == requirement.mask) {
                unique = &requirement;
                ++count;
                if (count > 1) break;
            }
        }
        if (count != 1 || unique == nullptr) continue;
        Mode output = add(unique->left, unique->right);
        if (zero(output) || support_contains(output, support, rep_lookup)) continue;
        if (zero(cross(unique->left, unique->right))) continue;
        std::set<int> lengths{norm2(unique->left), norm2(unique->right), norm2(output)};
        if (lengths.size() != 3) continue;
        result.push_back({
            output,
            unique->left,
            unique->right,
            primitive(cross(canonical(unique->left), canonical(unique->right))),
        });
    }
    std::sort(result.begin(), result.end(), [](const GenericPair& left, const GenericPair& right) {
        return std::tie(left.output, left.left, left.right)
            < std::tie(right.output, right.left, right.right);
    });
    return result;
}

int support_rank(Mask support, const std::vector<Mode>& reps) {
    std::array<int, 7> indices = decode_support(support);
    bool rank_one = true;
    for (int index = 1; index < 7; ++index) {
        rank_one = rank_one && zero(cross(reps[indices[0]], reps[indices[index]]));
    }
    if (rank_one) return 1;
    for (int first = 0; first < 5; ++first) {
        for (int second = first + 1; second < 6; ++second) {
            for (int third = second + 1; third < 7; ++third) {
                if (determinant(
                        reps[indices[first]], reps[indices[second]], reps[indices[third]]
                    ) != 0) {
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
    const std::vector<Triad>& triads,
    const std::array<int, MODE_COUNT>& rep_lookup,
    const std::array<std::vector<PairRequirement>, MODE_COUNT>& requirements,
    std::vector<GenericPair>* generic_output = nullptr
) {
    std::array<std::optional<Mode>, REP_COUNT> labels{};
    std::vector<GenericPair> pairs = generic_pairs(support, requirements, rep_lookup);
    if (generic_output != nullptr) *generic_output = pairs;
    for (const GenericPair& pair : pairs) {
        for (Mode endpoint : {pair.left, pair.right}) {
            int index = rep_lookup[mode_code(canonical(endpoint))];
            if (labels[index].has_value() && labels[index].value() != pair.normal) {
                return PlanarityReason::Conflict;
            }
            labels[index] = pair.normal;
        }
    }
    std::array<int, 7> indices = decode_support(support);
    for (int first = 0; first < 5; ++first) {
        for (int second = first + 1; second < 6; ++second) {
            for (int third = second + 1; third < 7; ++third) {
                const Triad& triad = triads[triple_key(
                    indices[first], indices[second], indices[third]
                )];
                if (!triad.active) continue;
                std::set<int> shells{norm2(triad.a), norm2(triad.b), norm2(triad.c)};
                if (shells.size() == 1) continue;
                Mode normal = primitive(cross(triad.a, triad.b));
                int forced = 0;
                for (int rep_index : {indices[first], indices[second], indices[third]}) {
                    forced += labels[rep_index].has_value() && labels[rep_index].value() == normal;
                }
                if (forced < 2) return PlanarityReason::Unresolved;
            }
        }
    }
    return PlanarityReason::AllTriadsZero;
}

std::vector<Plane> supporting_planes(const std::vector<Mode>& points) {
    std::set<Plane> result;
    for (int first = 0; first < static_cast<int>(points.size()) - 2; ++first) {
        for (int second = first + 1; second < static_cast<int>(points.size()) - 1; ++second) {
            for (int third = second + 1; third < static_cast<int>(points.size()); ++third) {
                Mode normal = cross(
                    sub(points[second], points[first]), sub(points[third], points[first])
                );
                if (zero(normal)) continue;
                int level = dot(normal, points[first]);
                bool all_nonpositive = true;
                bool all_nonnegative = true;
                for (Mode point : points) {
                    int offset = dot(normal, point) - level;
                    all_nonpositive = all_nonpositive && offset <= 0;
                    all_nonnegative = all_nonnegative && offset >= 0;
                }
                if (!all_nonpositive && !all_nonnegative) continue;
                if (all_nonnegative) {
                    normal = neg(normal);
                    level = -level;
                }
                int divisor = std::gcd(
                    std::gcd(std::gcd(std::abs(normal.x), std::abs(normal.y)), std::abs(normal.z)),
                    std::abs(level)
                );
                result.insert({
                    {normal.x / divisor, normal.y / divisor, normal.z / divisor},
                    level / divisor,
                });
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
    if (support_rank(support, reps) != 3) return false;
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
                if (dot(plane.normal, left) == plane.level
                    && dot(plane.normal, right) == plane.level) {
                    normals.push_back(plane.normal);
                }
            }
            bool edge = false;
            for (int first = 0; first < static_cast<int>(normals.size()) - 1 && !edge; ++first) {
                for (int second = first + 1; second < static_cast<int>(normals.size()); ++second) {
                    edge = edge || !zero(cross(normals[first], normals[second]));
                }
            }
            if (!edge) continue;
            for (auto [start, end] : {std::pair{left, right}, std::pair{right, left}}) {
                Mode direction = primitive(sub(end, start), true);
                auto& by_direction = rays[start];
                auto found = by_direction.find(direction);
                if (found == by_direction.end()
                    || norm2(sub(end, start)) < norm2(sub(found->second, start))) {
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
        for (int first = 0; first < static_cast<int>(eligible.size()) - 1; ++first) {
            for (int second = first + 1; second < static_cast<int>(eligible.size()); ++second) {
                if (determinant(vertex, eligible[first], eligible[second]) != 0) return true;
            }
        }
    }
    return false;
}

std::string mode_json(Mode mode) {
    return "[" + std::to_string(mode.x) + "," + std::to_string(mode.y) + ","
        + std::to_string(mode.z) + "]";
}

struct Counts {
    std::uint64_t no_triad = 0;
    std::uint64_t all_even = 0;
    std::uint64_t single_nonzero = 0;
    std::uint64_t killed = 0;
    std::uint64_t raw = 0;
    std::unordered_map<Mask, int> orbit_members;
};

std::uint64_t binomial(int n, int k) {
    std::uint64_t result = 1;
    for (int i = 1; i <= k; ++i) result = result * (n - k + i) / i;
    return result;
}

void require_equal(std::uint64_t actual, std::uint64_t expected, const std::string& label) {
    if (actual != expected) {
        throw std::runtime_error(
            label + " mismatch: " + std::to_string(actual) + " != " + std::to_string(expected)
        );
    }
}

int active_triad_count(Mask support, const std::vector<Triad>& triads) {
    std::array<int, 7> indices = decode_support(support);
    int count = 0;
    for (int first = 0; first < 5; ++first) {
        for (int second = first + 1; second < 6; ++second) {
            for (int third = second + 1; third < 7; ++third) {
                count += triads[triple_key(
                    indices[first], indices[second], indices[third]
                )].active;
            }
        }
    }
    return count;
}

void write_frontier_record(
    std::ofstream& output,
    Mask support,
    const std::vector<Mode>& reps,
    const std::vector<Triad>& triads,
    const std::array<int, MODE_COUNT>& rep_lookup,
    const std::array<std::array<int, REP_COUNT>, 24>& rotated,
    const std::array<std::vector<PairRequirement>, MODE_COUNT>& requirements
) {
    std::array<int, 7> indices = decode_support(support);
    std::vector<GenericPair> pairs = generic_pairs(support, requirements, rep_lookup);
    std::set<Mode> absent;
    std::vector<Mode> signed_modes = signed_modes_for_support(support, reps);
    for (Mode left : signed_modes) {
        for (Mode right : signed_modes) {
            Mode target = neg(add(left, right));
            if (!zero(target) && !support_contains(target, support, rep_lookup)) {
                absent.insert(target);
            }
        }
    }
    int actual_orbit_size = orbit_size(support, rotated);
    output << "{\"mask\":" << support << ",\"support\":[";
    for (int index = 0; index < 7; ++index) {
        if (index != 0) output << ',';
        output << mode_json(reps[indices[index]]);
    }
    output << "],\"orbit_size\":" << actual_orbit_size
           << ",\"stabilizer_size\":" << 24 / actual_orbit_size
           << ",\"support_rank\":" << support_rank(support, reps)
           << ",\"active_triad_count\":" << active_triad_count(support, triads)
           << ",\"generic_unique_signed_block_count\":" << pairs.size()
           << ",\"positive_absent_modes\":[";
    bool first_absent = true;
    for (Mode mode : absent) {
        if (!positive(mode)) continue;
        if (!first_absent) output << ',';
        first_absent = false;
        output << mode_json(mode);
    }
    output << "],\"generic_unique_blocks\":[";
    for (std::size_t index = 0; index < pairs.size(); ++index) {
        if (index != 0) output << ',';
        const GenericPair& pair = pairs[index];
        output << "{\"output\":" << mode_json(pair.output)
               << ",\"left\":" << mode_json(pair.left)
               << ",\"right\":" << mode_json(pair.right)
               << ",\"normal\":" << mode_json(pair.normal) << '}';
    }
    output << "]}\n";
}

void verify(int requested_threads, const std::string& frontier_path) {
    if (requested_threads < 1 || requested_threads > MAX_THREADS) {
        throw std::runtime_error("thread count must be between 1 and 28");
    }
#ifndef _OPENMP
    throw std::runtime_error("OpenMP support is required");
#else
    omp_set_dynamic(0);
    omp_set_num_threads(requested_threads);
#endif
    auto reps = representatives();
    std::array<int, MODE_COUNT> rep_lookup;
    rep_lookup.fill(-1);
    for (int index = 0; index < REP_COUNT; ++index) rep_lookup[mode_code(reps[index])] = index;
    auto [triads, ambient_triad_count] = triad_table(reps);
    if (ambient_triad_count != 534) throw std::runtime_error("wrong ambient triad count");
    auto requirements = representation_masks(reps, rep_lookup);
    auto rotated = rotation_indices(reps, rep_lookup);

    int thread_count = requested_threads;
    std::vector<Counts> locals(thread_count);

#pragma omp parallel for schedule(dynamic)
    for (int a = 0; a <= REP_COUNT - 7; ++a) {
        int thread = 0;
#ifdef _OPENMP
        thread = omp_get_thread_num();
#endif
        Counts& counts = locals[thread];
        for (int b = a + 1; b <= REP_COUNT - 6; ++b)
        for (int c = b + 1; c <= REP_COUNT - 5; ++c)
        for (int d = c + 1; d <= REP_COUNT - 4; ++d)
        for (int e = d + 1; e <= REP_COUNT - 3; ++e)
        for (int f = e + 1; f <= REP_COUNT - 2; ++f)
        for (int g = f + 1; g < REP_COUNT; ++g) {
            std::array<int, 7> selected{a, b, c, d, e, f, g};
            Mask support = (Mask{1} << a) | (Mask{1} << b) | (Mask{1} << c) |
                (Mask{1} << d) | (Mask{1} << e) | (Mask{1} << f) | (Mask{1} << g);
            int first_parity = parity_code(reps[a]);
            bool one_parity = true;
            for (int index : selected) one_parity = one_parity && parity_code(reps[index]) == first_parity;
            bool any_triad = false;
            bool any_survivor = false;
            for (int i = 0; i < 7 && !any_survivor; ++i) {
                for (int j = i + 1; j < 7 && !any_survivor; ++j) {
                    for (int k = j + 1; k < 7; ++k) {
                        const Triad& triad = triads[triple_key(selected[i], selected[j], selected[k])];
                        if (!triad.active) continue;
                        any_triad = true;
                        if (!one_parity && triad_survives(triad, support, rep_lookup, requirements)) {
                            any_survivor = true;
                            break;
                        }
                    }
                }
            }
            if (!any_triad) {
                ++counts.no_triad;
            } else if (one_parity) {
                if (first_parity == 0) ++counts.all_even;
                else ++counts.single_nonzero;
            } else if (any_survivor) {
                ++counts.raw;
                ++counts.orbit_members[canonical_mask(selected, rotated)];
            } else {
                ++counts.killed;
            }
        }
    }

    Counts total;
    for (auto& local : locals) {
        total.no_triad += local.no_triad;
        total.all_even += local.all_even;
        total.single_nonzero += local.single_nonzero;
        total.killed += local.killed;
        total.raw += local.raw;
        for (auto [key, count] : local.orbit_members) total.orbit_members[key] += count;
    }
    const std::uint64_t support_count = binomial(REP_COUNT, 7);
    require_equal(support_count, 491796152, "total support count");
    require_equal(total.no_triad, 292938609, "no-triad support count");
    require_equal(support_count - total.no_triad, 198857543, "triad-containing support count");
    require_equal(total.all_even, 1603, "all-even triad support count");
    require_equal(total.single_nonzero, 0, "single nonzero parity support count");
    require_equal(total.killed, 196201108, "first-filter killed support count");
    require_equal(total.raw, 2654832, "raw survivor count");
    require_equal(total.orbit_members.size(), 113595, "proper-cube orbit count");

    std::vector<std::pair<Mask, int>> orbits(
        total.orbit_members.begin(), total.orbit_members.end()
    );
    std::sort(orbits.begin(), orbits.end());
    std::vector<PlanarityReason> reasons(orbits.size());
    std::vector<unsigned char> edge_kills(orbits.size());
    std::vector<unsigned char> ranks(orbits.size());
    std::vector<unsigned char> actual_orbit_sizes(orbits.size());

#pragma omp parallel for schedule(dynamic, 64)
    for (std::int64_t orbit_index = 0;
         orbit_index < static_cast<std::int64_t>(orbits.size());
         ++orbit_index) {
        std::size_t index = static_cast<std::size_t>(orbit_index);
        Mask support = orbits[index].first;
        int actual_size = orbit_size(support, rotated);
        actual_orbit_sizes[index] = static_cast<unsigned char>(actual_size);
        ranks[index] = static_cast<unsigned char>(support_rank(support, reps));
        std::vector<GenericPair> pairs;
        PlanarityReason reason = planarity_reason(
            support, triads, rep_lookup, requirements, &pairs
        );
        reasons[index] = reason;
        if (reason == PlanarityReason::Conflict) {
            edge_kills[index] = static_cast<unsigned char>(
                populated_edge_kill(support, reps, pairs)
            );
        }
    }

    std::array<std::uint64_t, 25> orbit_size_counts{};
    std::array<std::uint64_t, 4> rank_counts{};
    std::uint64_t weighted_orbit_members = 0;
    std::uint64_t conflict_count = 0;
    std::uint64_t all_triads_zero_count = 0;
    std::uint64_t unresolved_count = 0;
    std::uint64_t populated_edge_count = 0;
    std::vector<Mask> unresolved;
    for (std::size_t index = 0; index < orbits.size(); ++index) {
        int actual_size = actual_orbit_sizes[index];
        if (actual_size < 1 || actual_size > 24 || orbits[index].second != actual_size) {
            throw std::runtime_error("orbit member count differs from exact rotation orbit size");
        }
        ++orbit_size_counts[actual_size];
        ++rank_counts[ranks[index]];
        weighted_orbit_members += static_cast<std::uint64_t>(orbits[index].second);
        if (reasons[index] == PlanarityReason::Conflict) {
            ++conflict_count;
            populated_edge_count += edge_kills[index];
        } else if (reasons[index] == PlanarityReason::AllTriadsZero) {
            ++all_triads_zero_count;
        } else {
            ++unresolved_count;
            unresolved.push_back(orbits[index].first);
        }
    }
    require_equal(weighted_orbit_members, total.raw, "weighted orbit member count");
    require_equal(orbit_size_counts[3], 8, "orbit-size-three count");
    require_equal(orbit_size_counts[6], 270, "orbit-size-six count");
    require_equal(orbit_size_counts[12], 5535, "orbit-size-twelve count");
    require_equal(orbit_size_counts[24], 107782, "orbit-size-twenty-four count");
    require_equal(rank_counts[1], 0, "rank-one orbit count");
    require_equal(rank_counts[2], 436, "rank-two orbit count");
    require_equal(rank_counts[3], 113159, "rank-three orbit count");
    require_equal(conflict_count, 113156, "planarity-conflict count");
    require_equal(all_triads_zero_count, 407, "all-active-triads-zero count");
    require_equal(unresolved_count, 32, "unresolved frontier count");
    require_equal(populated_edge_count, 112803, "populated-edge conflict count");

    std::ofstream frontier(frontier_path);
    if (!frontier) throw std::runtime_error("could not open frontier output");
    for (Mask support : unresolved) {
        write_frontier_record(
            frontier, support, reps, triads, rep_lookup, rotated, requirements
        );
    }
    frontier.close();
    if (!frontier) throw std::runtime_error("could not finish frontier output");

    std::cout
        << "{\"representatives\":" << reps.size()
        << ",\"ambient_triads\":" << ambient_triad_count
        << ",\"total_supports\":" << support_count
        << ",\"no_triad\":" << total.no_triad
        << ",\"triad_containing\":" << support_count - total.no_triad
        << ",\"all_even_triad\":" << total.all_even
        << ",\"single_nonzero_parity\":" << total.single_nonzero
        << ",\"first_filter_killed\":" << total.killed
        << ",\"raw_survivors\":" << total.raw
        << ",\"orbits\":" << orbits.size()
        << ",\"orbit_size_3\":" << orbit_size_counts[3]
        << ",\"orbit_size_6\":" << orbit_size_counts[6]
        << ",\"orbit_size_12\":" << orbit_size_counts[12]
        << ",\"orbit_size_24\":" << orbit_size_counts[24]
        << ",\"rank_1\":" << rank_counts[1]
        << ",\"rank_2\":" << rank_counts[2]
        << ",\"rank_3\":" << rank_counts[3]
        << ",\"planarity_conflict\":" << conflict_count
        << ",\"all_active_triads_zero\":" << all_triads_zero_count
        << ",\"unresolved\":" << unresolved_count
        << ",\"populated_edge_conflict\":" << populated_edge_count
        << ",\"frontier_records\":" << unresolved.size() << "}\n";
}

int main(int argc, char** argv) {
    try {
        if (argc != 4 || std::string(argv[1]) != "verify") {
            throw std::runtime_error("usage: verifier verify THREADS FRONTIER_PATH");
        }
        std::size_t consumed = 0;
        int threads = std::stoi(argv[2], &consumed);
        if (consumed != std::string(argv[2]).size()) {
            throw std::runtime_error("thread count is not an integer");
        }
        verify(threads, argv[3]);
        return 0;
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
