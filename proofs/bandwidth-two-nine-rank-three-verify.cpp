#define main bandwidth_two_eight_embedded_main
#include "bandwidth-two-eight-support-verify.cpp"
#undef main

#include <bit>
#include <functional>
#include <iomanip>
#include <limits>
#include <parallel/algorithm>
#include <sstream>

static_assert(std::numeric_limits<std::uint64_t>::digits == 64);
static_assert(std::numeric_limits<unsigned char>::digits == 8);

enum class NineReason : unsigned char {
    Conflict,
    AllTriadsZero,
    Unresolved,
};

struct MinimalResult {
    std::vector<Mask> canonical_orbits;
    std::uint64_t labeled_supports;
    std::uint64_t option_products;
    std::uint64_t generated_candidates;
};

std::vector<int> decode_nine_mask(Mask support) {
    std::vector<int> indices;
    while (support != 0) {
        const Mask bit = support & (~support + 1);
        indices.push_back(std::countr_zero(bit));
        support ^= bit;
    }
    return indices;
}

bool mixed_parity_mask(Mask support, const std::vector<Mode>& reps) {
    int seen = 0;
    for (int index : decode_nine_mask(support)) {
        seen |= 1 << parity_code(reps[index]);
    }
    return std::popcount(static_cast<unsigned>(seen)) >= 2;
}

bool raw_survives_nine(
    Mask support,
    const std::vector<Mode>& reps,
    const std::map<Mode, int>& lookup,
    const std::vector<Triad>& triads,
    const std::array<std::vector<PairRequirement>, OUTPUT_COUNT>& requirements
) {
    if (!mixed_parity_mask(support, reps)) {
        return false;
    }
    for (const Triad& triad : triads) {
        if (
            (triad.mask & support) == triad.mask
            && triad_survives(triad, support, lookup, requirements)
        ) {
            return true;
        }
    }
    return false;
}

bool has_raw_parent(
    Mask support,
    const std::vector<Mode>& reps,
    const std::map<Mode, int>& lookup,
    const std::vector<Triad>& triads,
    const std::array<std::vector<PairRequirement>, OUTPUT_COUNT>& requirements
) {
    for (int index : decode_nine_mask(support)) {
        if (
            raw_survives_nine(
                support ^ (Mask{1} << index), reps, lookup, triads, requirements
            )
        ) {
            return true;
        }
    }
    return false;
}

bool same_unordered_pair(Mode first, Mode second, Mode third, Mode fourth) {
    return std::minmax(first, second) == std::minmax(third, fourth);
}

std::array<std::vector<Mask>, 3> shield_options(
    const Triad& triad,
    const std::map<Mode, int>& lookup,
    const std::array<std::vector<PairRequirement>, OUTPUT_COUNT>& requirements
) {
    std::array<std::vector<Mask>, 3> result;
    for (int direction = 0; direction < 3; ++direction) {
        std::vector<Mask>& options = result[direction];
        options.push_back(0);
        const Mode left = triad.modes[direction];
        const Mode right = triad.modes[(direction + 1) % 3];
        const Mode difference = subtract(left, right);
        const std::set<int> lengths{
            norm_squared(left), norm_squared(right), norm_squared(difference)
        };
        if (lengths.size() != 3) {
            continue;
        }
        if (max_abs(difference) <= 2 && !is_zero(difference)) {
            const Mask difference_bit = Mask{1} << lookup.at(canonical(difference));
            if ((difference_bit & triad.mask) == 0) {
                options.push_back(difference_bit);
            }
        }
        const Mode base_right = negate(right);
        for (const PairRequirement& requirement : requirements[output_index(difference)]) {
            if (
                !same_unordered_pair(
                    requirement.left, requirement.right, left, base_right
                )
            ) {
                options.push_back(requirement.mask);
            }
        }
        std::sort(options.begin(), options.end());
        options.erase(std::unique(options.begin(), options.end()), options.end());
    }
    return result;
}

MinimalResult generate_no_parent_orbits(
    const std::vector<Mode>& reps,
    const std::map<Mode, int>& lookup,
    const std::vector<Triad>& triads,
    const std::array<std::vector<PairRequirement>, OUTPUT_COUNT>& requirements,
    const std::array<std::array<int, REPRESENTATIVE_COUNT>, 24>& rotations
) {
    std::vector<Mask> generated;
    std::uint64_t option_products = 0;
    for (const Triad& triad : triads) {
        const auto options = shield_options(triad, lookup, requirements);
        for (Mask first : options[0]) {
            for (Mask second : options[1]) {
                for (Mask third : options[2]) {
                    ++option_products;
                    const Mask base = triad.mask | first | second | third;
                    const int size = std::popcount(base);
                    if (size == 9) {
                        generated.push_back(base);
                    } else if (size == 8) {
                        for (int index = 0; index < REPRESENTATIVE_COUNT; ++index) {
                            const Mask bit = Mask{1} << index;
                            if ((base & bit) == 0) {
                                generated.push_back(base | bit);
                            }
                        }
                    }
                }
            }
        }
    }
    __gnu_parallel::sort(generated.begin(), generated.end());
    generated.erase(std::unique(generated.begin(), generated.end()), generated.end());
    const std::uint64_t generated_candidates = generated.size();

    std::vector<Mask> labeled;
    std::vector<Mask> canonical_orbits;
    for (Mask support : generated) {
        if (
            raw_survives_nine(support, reps, lookup, triads, requirements)
            && !has_raw_parent(support, reps, lookup, triads, requirements)
        ) {
            labeled.push_back(support);
            canonical_orbits.push_back(canonical_mask(support, rotations));
        }
    }
    __gnu_parallel::sort(labeled.begin(), labeled.end());
    labeled.erase(std::unique(labeled.begin(), labeled.end()), labeled.end());
    __gnu_parallel::sort(canonical_orbits.begin(), canonical_orbits.end());
    canonical_orbits.erase(
        std::unique(canonical_orbits.begin(), canonical_orbits.end()),
        canonical_orbits.end()
    );
    return {
        std::move(canonical_orbits), labeled.size(), option_products, generated_candidates
    };
}

std::vector<Mask> enumerate_eight_parent_orbits(
    int threads,
    const std::vector<Mode>& reps,
    const std::map<Mode, int>& lookup,
    const std::vector<Triad>& triads,
    const std::array<std::vector<PairRequirement>, OUTPUT_COUNT>& requirements,
    const std::array<std::array<int, REPRESENTATIVE_COUNT>, 24>& rotations,
    std::uint64_t& raw_supports
) {
    const auto triad_table = triad_index_table(triads);
    std::vector<std::vector<Mask>> thread_survivors(threads);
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
                                        const std::vector<int> active =
                                            active_triad_indices(indices, triad_table);
                                        if (active.empty() || !mixed_parity(indices, reps)) {
                                            continue;
                                        }
                                        Mask support = 0;
                                        for (int index : indices) {
                                            support |= Mask{1} << index;
                                        }
                                        bool survives = false;
                                        for (int triad_index : active) {
                                            if (
                                                triad_survives(
                                                    triads[triad_index],
                                                    support,
                                                    lookup,
                                                    requirements
                                                )
                                            ) {
                                                survives = true;
                                                break;
                                            }
                                        }
                                        if (survives) {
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
    }

    raw_supports = 0;
    for (const std::vector<Mask>& values : thread_survivors) {
        raw_supports += values.size();
    }
    std::vector<Mask> parents;
    parents.reserve(raw_supports);
    for (std::vector<Mask>& values : thread_survivors) {
        parents.insert(parents.end(), values.begin(), values.end());
    }
#pragma omp parallel for schedule(static)
    for (std::int64_t index = 0; index < static_cast<std::int64_t>(parents.size()); ++index) {
        parents[index] = canonical_mask(parents[index], rotations);
    }
    __gnu_parallel::sort(parents.begin(), parents.end());
    parents.erase(std::unique(parents.begin(), parents.end()), parents.end());
    return parents;
}

NineReason fast_planarity_reason(
    Mask support,
    const std::vector<Mode>& reps,
    const std::map<Mode, int>& lookup,
    const std::vector<Triad>& triads
) {
    const std::vector<Mode> signed_modes = signed_modes_for_support(support, reps);
    std::array<unsigned char, OUTPUT_COUNT> counts{};
    std::array<Mode, OUTPUT_COUNT> first_left{};
    std::array<Mode, OUTPUT_COUNT> first_right{};
    std::array<unsigned short, 171> touched{};
    int touched_count = 0;
    for (int left_index = 0; left_index < static_cast<int>(signed_modes.size()); ++left_index) {
        for (
            int right_index = left_index;
            right_index < static_cast<int>(signed_modes.size());
            ++right_index
        ) {
            const Mode left = signed_modes[left_index];
            const Mode right = signed_modes[right_index];
            const int index = output_index(add(left, right));
            if (counts[index] == 0) {
                touched[touched_count++] = static_cast<unsigned short>(index);
                first_left[index] = left;
                first_right[index] = right;
            }
            ++counts[index];
        }
    }

    std::array<Mode, REPRESENTATIVE_COUNT> labels{};
    Mask labeled = 0;
    for (int touched_index = 0; touched_index < touched_count; ++touched_index) {
        const int index = touched[touched_index];
        if (counts[index] != 1) {
            continue;
        }
        const Mode left = first_left[index];
        const Mode right = first_right[index];
        const Mode output = add(left, right);
        if (
            is_zero(output) || signed_contains(output, support, lookup)
            || is_zero(cross(left, right))
        ) {
            continue;
        }
        const int left_length = norm_squared(left);
        const int right_length = norm_squared(right);
        const int output_length = norm_squared(output);
        if (
            left_length == right_length || left_length == output_length
            || right_length == output_length
        ) {
            continue;
        }
        const Mode normal = primitive(cross(canonical(left), canonical(right)));
        for (Mode endpoint : {left, right}) {
            const int representative = lookup.at(canonical(endpoint));
            const Mask bit = Mask{1} << representative;
            if ((labeled & bit) != 0 && labels[representative] != normal) {
                return NineReason::Conflict;
            }
            labeled |= bit;
            labels[representative] = normal;
        }
    }

    for (const Triad& triad : triads) {
        if ((triad.mask & support) != triad.mask) {
            continue;
        }
        std::set<int> shells;
        for (Mode mode : triad.modes) {
            shells.insert(norm_squared(mode));
        }
        if (shells.size() == 1) {
            continue;
        }
        const Mode normal = primitive(cross(triad.modes[0], triad.modes[1]));
        int forced = 0;
        for (int representative : triad.representative_indices) {
            const Mask bit = Mask{1} << representative;
            forced += (labeled & bit) != 0 && labels[representative] == normal;
        }
        if (forced < 2) {
            return NineReason::Unresolved;
        }
    }
    return NineReason::AllTriadsZero;
}

int rank_nine(Mask support, const std::vector<Mode>& reps) {
    const std::vector<int> indices = decode_nine_mask(support);
    for (int first = 0; first < 7; ++first) {
        for (int second = first + 1; second < 8; ++second) {
            for (int third = second + 1; third < 9; ++third) {
                if (
                    determinant(
                        reps[indices[first]], reps[indices[second]], reps[indices[third]]
                    ) != 0
                ) {
                    return 3;
                }
            }
        }
    }
    return 2;
}

bool nearest_hull_edge_nine(
    Mode left,
    Mode right,
    const std::vector<Mode>& points
) {
    const Mode direction = subtract(right, left);
    const int distance = norm_squared(direction);
    for (Mode point : points) {
        const Mode offset = subtract(point, left);
        if (
            !is_zero(offset) && is_zero(cross(direction, offset))
            && dot(direction, offset) > 0 && norm_squared(offset) < distance
        ) {
            return false;
        }
    }
    std::optional<Mode> first_normal;
    for (Mode third : points) {
        const Mode normal = cross(direction, subtract(third, left));
        if (is_zero(normal)) {
            continue;
        }
        bool nonpositive = true;
        bool nonnegative = true;
        for (Mode point : points) {
            const int offset = dot(normal, subtract(point, left));
            nonpositive = nonpositive && offset <= 0;
            nonnegative = nonnegative && offset >= 0;
        }
        if (!nonpositive && !nonnegative) {
            continue;
        }
        if (!first_normal.has_value()) {
            first_normal = normal;
        } else if (!is_zero(cross(first_normal.value(), normal))) {
            return true;
        }
    }
    return false;
}

bool populated_edge_kill_nine(
    Mask support,
    const std::vector<Mode>& reps,
    const std::map<Mode, int>& lookup
) {
    if (rank_nine(support, reps) != 3) {
        return false;
    }
    const std::vector<Mode> points = signed_modes_for_support(support, reps);
    std::array<unsigned char, OUTPUT_COUNT> counts{};
    std::array<Mode, OUTPUT_COUNT> first_left{};
    std::array<Mode, OUTPUT_COUNT> first_right{};
    std::array<unsigned short, 171> touched{};
    int touched_count = 0;
    for (int left_index = 0; left_index < static_cast<int>(points.size()); ++left_index) {
        for (int right_index = left_index; right_index < static_cast<int>(points.size()); ++right_index) {
            const Mode left = points[left_index];
            const Mode right = points[right_index];
            const int index = output_index(add(left, right));
            if (counts[index] == 0) {
                touched[touched_count++] = static_cast<unsigned short>(index);
                first_left[index] = left;
                first_right[index] = right;
            }
            ++counts[index];
        }
    }
    std::map<Mode, std::vector<Mode>> eligible;
    for (int touched_index = 0; touched_index < touched_count; ++touched_index) {
        const int index = touched[touched_index];
        if (counts[index] != 1) {
            continue;
        }
        const Mode left = first_left[index];
        const Mode right = first_right[index];
        const Mode output = add(left, right);
        if (
            is_zero(output) || signed_contains(output, support, lookup)
            || is_zero(cross(left, right))
        ) {
            continue;
        }
        const std::set<int> lengths{
            norm_squared(left), norm_squared(right), norm_squared(output)
        };
        if (lengths.size() != 3 || !nearest_hull_edge_nine(left, right, points)) {
            continue;
        }
        eligible[left].push_back(right);
        eligible[right].push_back(left);
    }
    for (const auto& [vertex, endpoints] : eligible) {
        for (int first = 0; first < static_cast<int>(endpoints.size()) - 1; ++first) {
            for (int second = first + 1; second < static_cast<int>(endpoints.size()); ++second) {
                if (determinant(vertex, endpoints[first], endpoints[second]) != 0) {
                    return true;
                }
            }
        }
    }
    return false;
}

std::uint64_t splitmix_nine(std::uint64_t value) {
    value += 0x9e3779b97f4a7c15ULL;
    value = (value ^ (value >> 30U)) * 0xbf58476d1ce4e5b9ULL;
    value = (value ^ (value >> 27U)) * 0x94d049bb133111ebULL;
    return value ^ (value >> 31U);
}

void fingerprint_add(std::array<std::uint64_t, 4>& fingerprint, Mask support) {
    constexpr std::array<std::uint64_t, 4> salts{
        0x243f6a8885a308d3ULL,
        0x13198a2e03707344ULL,
        0xa4093822299f31d0ULL,
        0x082efa98ec4e6c89ULL,
    };
    for (int index = 0; index < 4; ++index) {
        fingerprint[index] += splitmix_nine(support ^ salts[index]);
    }
}

std::string fingerprint_hex(const std::array<std::uint64_t, 4>& fingerprint) {
    std::ostringstream output;
    output << std::hex << std::setfill('0');
    for (std::uint64_t value : fingerprint) {
        output << std::setw(16) << value;
    }
    return output.str();
}

std::uint64_t choose(int total, int selected) {
    std::uint64_t result = 1;
    for (int index = 1; index <= selected; ++index) {
        result = result * static_cast<std::uint64_t>(total - selected + index)
            / static_cast<std::uint64_t>(index);
    }
    return result;
}

void verify_nine(int threads, const std::string& frontier_path) {
    if (threads < 1 || threads > MAX_THREADS) {
        throw std::runtime_error("thread count must be between one and 28");
    }
    omp_set_dynamic(0);
    omp_set_num_threads(threads);
    const std::vector<Mode> reps = representatives();
    const auto lookup = representative_lookup(reps);
    const std::vector<Triad> triads = ambient_triads(reps, lookup);
    const auto requirements = pair_requirements(reps, lookup);
    const auto rotations = rotation_indices(reps, lookup);

    std::uint64_t eight_raw_supports = 0;
    std::vector<Mask> parents = enumerate_eight_parent_orbits(
        threads,
        reps,
        lookup,
        triads,
        requirements,
        rotations,
        eight_raw_supports
    );
    if (eight_raw_supports != 45'800'223 || parents.size() != 1'923'744) {
        throw std::runtime_error("fresh size-eight parent census mismatch");
    }

    constexpr std::size_t extension_occurrences = 103'882'176;
    std::vector<Mask> children(extension_occurrences);
#pragma omp parallel for schedule(static)
    for (std::int64_t parent_index = 0; parent_index < static_cast<std::int64_t>(parents.size()); ++parent_index) {
        const Mask parent = parents[parent_index];
        std::size_t output = static_cast<std::size_t>(parent_index) * 54;
        for (int representative = 0; representative < REPRESENTATIVE_COUNT; ++representative) {
            const Mask bit = Mask{1} << representative;
            if ((parent & bit) == 0) {
                children[output++] = canonical_mask(parent | bit, rotations);
            }
        }
        if (output != static_cast<std::size_t>(parent_index + 1) * 54) {
            throw std::runtime_error("parent extension count mismatch");
        }
    }
    std::vector<Mask>().swap(parents);
    __gnu_parallel::sort(children.begin(), children.end());
    children.erase(std::unique(children.begin(), children.end()), children.end());
    const std::uint64_t parent_child_orbits = children.size();

    MinimalResult minimal = generate_no_parent_orbits(
        reps, lookup, triads, requirements, rotations
    );
    children.insert(
        children.end(), minimal.canonical_orbits.begin(), minimal.canonical_orbits.end()
    );
    __gnu_parallel::sort(children.begin(), children.end());
    children.erase(std::unique(children.begin(), children.end()), children.end());

    std::vector<std::uint64_t> weighted_counts(threads, 0);
    std::vector<std::array<std::uint64_t, 4>> fingerprints(threads);
    std::vector<std::array<std::uint64_t, 4>> reason_counts(threads);
    std::vector<std::array<std::array<std::uint64_t, 4>, 4>> rank_reasons(threads);
    std::vector<std::array<std::uint64_t, 25>> orbit_sizes(threads);
    std::vector<std::array<std::uint64_t, 25>> frontier_orbit_sizes(threads);
    std::vector<std::array<std::uint64_t, 4>> frontier_ranks(threads);
    std::vector<std::uint64_t> populated_edges(threads, 0);
    std::vector<std::vector<Mask>> unresolved_by_thread(threads);
#pragma omp parallel
    {
        const int thread = omp_get_thread_num();
#pragma omp for schedule(dynamic, 256)
        for (std::int64_t index = 0; index < static_cast<std::int64_t>(children.size()); ++index) {
            const Mask support = children[index];
            std::array<Mask, 24> images{};
            for (int rotation = 0; rotation < 24; ++rotation) {
                images[rotation] = rotate_mask(support, rotation, rotations);
            }
            std::sort(images.begin(), images.end());
            const auto unique_end = std::unique(images.begin(), images.end());
            const int current_orbit_size = static_cast<int>(unique_end - images.begin());
            weighted_counts[thread] += current_orbit_size;
            ++orbit_sizes[thread][current_orbit_size];
            for (auto image = images.begin(); image != unique_end; ++image) {
                fingerprint_add(fingerprints[thread], *image);
            }

            const NineReason reason = fast_planarity_reason(support, reps, lookup, triads);
            const int rank = rank_nine(support, reps);
            ++reason_counts[thread][static_cast<int>(reason)];
            ++rank_reasons[thread][rank][static_cast<int>(reason)];
            if (
                reason == NineReason::Conflict
                && populated_edge_kill_nine(support, reps, lookup)
            ) {
                ++populated_edges[thread];
            }
            if (reason == NineReason::Unresolved) {
                ++frontier_orbit_sizes[thread][current_orbit_size];
                ++frontier_ranks[thread][rank];
                unresolved_by_thread[thread].push_back(support);
            }
        }
    }

    std::uint64_t weighted = 0;
    std::uint64_t populated_edge = 0;
    std::array<std::uint64_t, 4> fingerprint{};
    std::array<std::uint64_t, 4> reasons{};
    std::array<std::array<std::uint64_t, 4>, 4> ranks{};
    std::array<std::uint64_t, 25> total_orbit_sizes{};
    std::array<std::uint64_t, 25> total_frontier_orbit_sizes{};
    std::array<std::uint64_t, 4> total_frontier_ranks{};
    std::vector<Mask> unresolved;
    for (int thread = 0; thread < threads; ++thread) {
        weighted += weighted_counts[thread];
        populated_edge += populated_edges[thread];
        for (int index = 0; index < 4; ++index) {
            fingerprint[index] += fingerprints[thread][index];
            reasons[index] += reason_counts[thread][index];
            total_frontier_ranks[index] += frontier_ranks[thread][index];
            for (int reason = 0; reason < 4; ++reason) {
                ranks[index][reason] += rank_reasons[thread][index][reason];
            }
        }
        for (int index = 0; index < 25; ++index) {
            total_orbit_sizes[index] += orbit_sizes[thread][index];
            total_frontier_orbit_sizes[index] += frontier_orbit_sizes[thread][index];
        }
        unresolved.insert(
            unresolved.end(),
            unresolved_by_thread[thread].begin(),
            unresolved_by_thread[thread].end()
        );
    }
    std::sort(unresolved.begin(), unresolved.end());
    std::ofstream frontier(frontier_path);
    for (Mask support : unresolved) {
        frontier << support << '\n';
    }
    if (!frontier) {
        throw std::runtime_error("failed to write frontier masks");
    }

    const std::uint64_t total_supports = choose(REPRESENTATIVE_COUNT, 9);
    const std::uint64_t raw_with_parent = weighted - minimal.labeled_supports;
    std::cout
        << "{\"representatives\":" << reps.size()
        << ",\"ambient_triads\":" << triads.size()
        << ",\"total_supports\":" << total_supports
        << ",\"eight_raw_supports\":" << eight_raw_supports
        << ",\"parent_orbits\":" << 1'923'744
        << ",\"extension_occurrences\":" << extension_occurrences
        << ",\"parent_child_orbits\":" << parent_child_orbits
        << ",\"minimal_option_products\":" << minimal.option_products
        << ",\"minimal_generated_candidates\":" << minimal.generated_candidates
        << ",\"minimal_orbits\":" << minimal.canonical_orbits.size()
        << ",\"raw_supports\":" << weighted
        << ",\"raw_with_parent\":" << raw_with_parent
        << ",\"raw_without_parent\":" << minimal.labeled_supports
        << ",\"raw_orbits\":" << children.size()
        << ",\"raw_fingerprint\":\"" << fingerprint_hex(fingerprint) << '"'
        << ",\"planarity_conflict\":"
        << reasons[static_cast<int>(NineReason::Conflict)]
        << ",\"all_active_triads_zero\":"
        << reasons[static_cast<int>(NineReason::AllTriadsZero)]
        << ",\"unresolved\":" << reasons[static_cast<int>(NineReason::Unresolved)]
        << ",\"populated_edge_conflict\":" << populated_edge
        << ",\"rank_two_conflict\":"
        << ranks[2][static_cast<int>(NineReason::Conflict)]
        << ",\"rank_two_all_zero\":"
        << ranks[2][static_cast<int>(NineReason::AllTriadsZero)]
        << ",\"rank_two_unresolved\":"
        << ranks[2][static_cast<int>(NineReason::Unresolved)]
        << ",\"rank_three_conflict\":"
        << ranks[3][static_cast<int>(NineReason::Conflict)]
        << ",\"rank_three_all_zero\":"
        << ranks[3][static_cast<int>(NineReason::AllTriadsZero)]
        << ",\"rank_three_unresolved\":"
        << ranks[3][static_cast<int>(NineReason::Unresolved)]
        << ",\"orbit_size_3\":" << total_orbit_sizes[3]
        << ",\"orbit_size_4\":" << total_orbit_sizes[4]
        << ",\"orbit_size_6\":" << total_orbit_sizes[6]
        << ",\"orbit_size_8\":" << total_orbit_sizes[8]
        << ",\"orbit_size_12\":" << total_orbit_sizes[12]
        << ",\"orbit_size_24\":" << total_orbit_sizes[24]
        << ",\"frontier_rank_two\":" << total_frontier_ranks[2]
        << ",\"frontier_rank_three\":" << total_frontier_ranks[3]
        << ",\"frontier_orbit_size_4\":" << total_frontier_orbit_sizes[4]
        << ",\"frontier_orbit_size_6\":" << total_frontier_orbit_sizes[6]
        << ",\"frontier_orbit_size_12\":" << total_frontier_orbit_sizes[12]
        << ",\"frontier_records\":" << unresolved.size() << "}\n";
}

#ifndef BANDWIDTH_TWO_NINE_EMBEDDED
int main(int argc, char** argv) {
    try {
        if (argc != 4 || std::string(argv[1]) != "verify") {
            throw std::runtime_error("usage: verify THREADS FRONTIER");
        }
        verify_nine(std::stoi(argv[2]), argv[3]);
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
    return 0;
}
#endif
