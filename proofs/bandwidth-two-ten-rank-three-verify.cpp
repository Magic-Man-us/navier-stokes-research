#define BANDWIDTH_TWO_NINE_EMBEDDED 1
#include "bandwidth-two-nine-rank-three-verify.cpp"
#undef BANDWIDTH_TWO_NINE_EMBEDDED

#include <atomic>
#include <bit>
#include <chrono>
#include <cstdint>
#include <filesystem>
#include <functional>
#include <iomanip>
#include <limits>
#include <sstream>
#include <sys/resource.h>

constexpr int TEN_BUCKET_COUNT = 32;
constexpr std::size_t TEN_BUFFER_MASKS = 32'768;
constexpr std::uint64_t SIZE_NINE_ORBITS = 25'583'604;
constexpr std::uint64_t SIZE_TEN_OCCURRENCES = SIZE_NINE_ORBITS * 53;

static_assert(std::numeric_limits<Mask>::digits == 64);
static_assert(std::endian::native == std::endian::little);
static_assert(SIZE_TEN_OCCURRENCES == 1'355'931'012ULL);

long maximum_resident_kib_ten() {
    rusage usage{};
    if (getrusage(RUSAGE_SELF, &usage) != 0) {
        throw std::runtime_error("getrusage failed");
    }
    return usage.ru_maxrss;
}

void write_binary_ten(const std::filesystem::path& path, const std::vector<Mask>& values) {
    std::ofstream output(path, std::ios::binary | std::ios::trunc);
    output.write(
        reinterpret_cast<const char*>(values.data()),
        static_cast<std::streamsize>(values.size() * sizeof(Mask))
    );
    if (!output) throw std::runtime_error("could not write binary mask file");
}

std::vector<Mask> read_binary_ten(const std::filesystem::path& path) {
    const std::uintmax_t bytes = std::filesystem::file_size(path);
    if (bytes % sizeof(Mask) != 0) throw std::runtime_error("misaligned binary mask file");
    std::vector<Mask> values(bytes / sizeof(Mask));
    std::ifstream input(path, std::ios::binary);
    input.read(
        reinterpret_cast<char*>(values.data()),
        static_cast<std::streamsize>(bytes)
    );
    if (!input) throw std::runtime_error("could not read binary mask file");
    return values;
}

std::vector<int> decode_ten(Mask support) {
    std::vector<int> result;
    while (support != 0) {
        Mask bit = support & (~support + 1);
        result.push_back(std::countr_zero(bit));
        support ^= bit;
    }
    return result;
}

bool mixed_ten(Mask support, const std::vector<Mode>& reps) {
    unsigned seen = 0;
    for (int index : decode_ten(support)) seen |= 1U << parity_code(reps[index]);
    return std::popcount(seen) >= 2;
}

bool raw_ten(
    Mask support,
    const std::vector<Mode>& reps,
    const std::map<Mode, int>& lookup,
    const std::vector<Triad>& triads,
    const std::array<std::vector<PairRequirement>, OUTPUT_COUNT>& requirements
) {
    if (!mixed_ten(support, reps)) return false;
    for (const Triad& triad : triads) {
        if ((triad.mask & support) == triad.mask
            && triad_survives(triad, support, lookup, requirements)) {
            return true;
        }
    }
    return false;
}

int raw_parent_count_ten(
    Mask support,
    const std::vector<Mode>& reps,
    const std::map<Mode, int>& lookup,
    const std::vector<Triad>& triads,
    const std::array<std::vector<PairRequirement>, OUTPUT_COUNT>& requirements
) {
    int count = 0;
    Mask remaining = support;
    while (remaining != 0) {
        Mask bit = remaining & (~remaining + 1);
        count += raw_ten(support ^ bit, reps, lookup, triads, requirements);
        remaining ^= bit;
    }
    return count;
}

std::string fingerprint_string(const std::array<std::uint64_t, 4>& fingerprint) {
    std::ostringstream output;
    output << std::hex << std::setfill('0');
    for (std::uint64_t value : fingerprint) output << std::setw(16) << value;
    return output.str();
}

std::string indexed_name(std::string_view prefix, int first, int second, std::string_view suffix) {
    std::ostringstream output;
    output << prefix << std::setfill('0') << std::setw(2) << first << '-'
           << std::setw(2) << second << suffix;
    return output.str();
}

void parity_loophole(const std::filesystem::path& output_path) {
    auto started = std::chrono::steady_clock::now();
    std::vector<Mode> reps = representatives();
    auto lookup = representative_lookup(reps);
    std::vector<Triad> triads = ambient_triads(reps, lookup);
    auto requirements = pair_requirements(reps, lookup);
    std::vector<int> even;
    std::vector<int> odd;
    for (int index = 0; index < REPRESENTATIVE_COUNT; ++index) {
        (parity_code(reps[index]) == 0 ? even : odd).push_back(index);
    }
    if (even.size() != 13 || odd.size() != 49) {
        throw std::runtime_error("wrong parity class sizes");
    }
    std::uint64_t total = 0;
    std::uint64_t raw = 0;
    std::uint64_t minimal = 0;
    std::array<std::uint64_t, 11> parent_histogram{};
    std::array<std::uint64_t, 4> raw_fingerprint{};
    std::array<int, 9> chosen{};
    std::function<void(int, int)> enumerate = [&](int offset, int depth) {
        if (depth != 9) {
            int remaining = 9 - depth;
            for (int position = offset;
                 position <= static_cast<int>(even.size()) - remaining;
                 ++position) {
                chosen[depth] = even[position];
                enumerate(position + 1, depth + 1);
            }
            return;
        }
        Mask core = 0;
        for (int index : chosen) core |= Mask{1} << index;
        for (int odd_index : odd) {
            ++total;
            Mask support = core | (Mask{1} << odd_index);
            if (!raw_ten(support, reps, lookup, triads, requirements)) continue;
            ++raw;
            fingerprint_add(raw_fingerprint, support);
            int parents = raw_parent_count_ten(support, reps, lookup, triads, requirements);
            ++parent_histogram[parents];
            minimal += parents == 0;
        }
    };
    enumerate(0, 0);
    if (total != 35'035 || raw != 18'854 || minimal != 0 || parent_histogram[0] != 0) {
        throw std::runtime_error("parity loophole certificate mismatch");
    }
    std::ofstream output(output_path);
    output << "candidate_supports=" << total << '\n'
           << "raw_supports=" << raw << '\n'
           << "deletion_minimal_supports=" << minimal << '\n'
           << "raw_fingerprint=" << fingerprint_string(raw_fingerprint) << '\n'
           << "raw_parent_histogram=";
    for (int index = 0; index <= 10; ++index) {
        if (index != 0) output << ',';
        output << parent_histogram[index];
    }
    output << '\n';
    if (!output) throw std::runtime_error("could not write parity output");
    double seconds = std::chrono::duration<double>(
        std::chrono::steady_clock::now() - started
    ).count();
    std::cout << "parity candidates=" << total << " raw=" << raw << " minimal=" << minimal
              << " seconds=" << std::setprecision(12) << seconds
              << " rss_kib=" << maximum_resident_kib_ten() << '\n';
}

void build_size_nine_orbits(
    int threads,
    const std::filesystem::path& output_path,
    const std::filesystem::path& summary_path
) {
    auto started = std::chrono::steady_clock::now();
    omp_set_dynamic(0);
    omp_set_num_threads(threads);
    std::vector<Mode> reps = representatives();
    auto lookup = representative_lookup(reps);
    std::vector<Triad> triads = ambient_triads(reps, lookup);
    auto requirements = pair_requirements(reps, lookup);
    auto rotations = rotation_indices(reps, lookup);
    std::uint64_t size_eight_raw_supports = 0;
    std::vector<Mask> parents = enumerate_eight_parent_orbits(
        threads,
        reps,
        lookup,
        triads,
        requirements,
        rotations,
        size_eight_raw_supports
    );
    if (size_eight_raw_supports != 45'800'223 || parents.size() != 1'923'744) {
        throw std::runtime_error("fresh size-eight parent census mismatch");
    }
    constexpr std::size_t extension_count = 103'882'176;
    std::vector<Mask> children(extension_count);
#pragma omp parallel for schedule(static)
    for (std::int64_t parent_index = 0;
         parent_index < static_cast<std::int64_t>(parents.size());
         ++parent_index) {
        Mask parent = parents[parent_index];
        std::size_t output = static_cast<std::size_t>(parent_index) * 54;
        for (int representative = 0; representative < REPRESENTATIVE_COUNT; ++representative) {
            Mask bit = Mask{1} << representative;
            if ((parent & bit) == 0) children[output++] = canonical_mask(parent | bit, rotations);
        }
        if (output != static_cast<std::size_t>(parent_index + 1) * 54) {
            throw std::runtime_error("wrong size-nine extension count");
        }
    }
    __gnu_parallel::sort(children.begin(), children.end());
    children.erase(std::unique(children.begin(), children.end()), children.end());
    std::uint64_t parent_child_orbits = children.size();
    MinimalResult minimal = generate_no_parent_orbits(
        reps, lookup, triads, requirements, rotations
    );
    if (minimal.canonical_orbits.size() != 9'820
        || minimal.labeled_supports != 235'416
        || minimal.option_products != 818'082
        || minimal.generated_candidates != 11'831'958) {
        throw std::runtime_error("fresh size-nine no-parent census mismatch");
    }
    children.insert(
        children.end(), minimal.canonical_orbits.begin(), minimal.canonical_orbits.end()
    );
    __gnu_parallel::sort(children.begin(), children.end());
    children.erase(std::unique(children.begin(), children.end()), children.end());
    if (children.size() != SIZE_NINE_ORBITS) throw std::runtime_error("wrong size-nine orbit count");
    for (Mask support : children) {
        if (std::popcount(support) != 9 || canonical_mask(support, rotations) != support) {
            throw std::runtime_error("invalid canonical size-nine mask");
        }
    }
    write_binary_ten(output_path, children);
    std::ofstream summary(summary_path);
    summary << "size_eight_raw_supports=" << size_eight_raw_supports << '\n'
            << "size_eight_parent_orbits=" << parents.size() << '\n'
            << "extension_occurrences=" << extension_count << '\n'
            << "parent_child_orbits=" << parent_child_orbits << '\n'
            << "minimal_option_products=" << minimal.option_products << '\n'
            << "minimal_generated_candidates=" << minimal.generated_candidates << '\n'
            << "minimal_labeled_supports=" << minimal.labeled_supports << '\n'
            << "minimal_orbits=" << minimal.canonical_orbits.size() << '\n'
            << "size_nine_raw_orbits=" << children.size() << '\n'
            << "binary_bytes=" << children.size() * sizeof(Mask) << '\n';
    if (!summary) throw std::runtime_error("could not write size-nine summary");
    double seconds = std::chrono::duration<double>(
        std::chrono::steady_clock::now() - started
    ).count();
    std::cout << "size9 orbits=" << children.size() << " seconds=" << std::setprecision(12)
              << seconds << " rss_kib=" << maximum_resident_kib_ten() << '\n';
}

void flush_masks(std::ofstream& output, std::vector<Mask>& values) {
    output.write(reinterpret_cast<const char*>(values.data()), values.size() * sizeof(Mask));
    if (!output) throw std::runtime_error("could not write occurrence shard");
    values.clear();
}

void emit_size_ten(
    int threads,
    const std::filesystem::path& size_nine_path,
    const std::filesystem::path& directory,
    const std::filesystem::path& summary_path
) {
    auto started = std::chrono::steady_clock::now();
    omp_set_dynamic(0);
    omp_set_num_threads(threads);
    std::filesystem::create_directories(directory);
    std::vector<Mask> parents = read_binary_ten(size_nine_path);
    if (parents.size() != SIZE_NINE_ORBITS) throw std::runtime_error("wrong size-nine input count");
    std::vector<Mode> reps = representatives();
    auto lookup = representative_lookup(reps);
    auto rotations = rotation_indices(reps, lookup);
    std::vector<std::uint64_t> thread_counts(threads, 0);
    std::vector<std::array<std::uint64_t, 4>> thread_fingerprints(threads);
    int actual_threads = 0;
#pragma omp parallel
    {
        int thread = omp_get_thread_num();
#pragma omp single
        actual_threads = omp_get_num_threads();
        std::array<std::ofstream, TEN_BUCKET_COUNT> outputs;
        std::array<std::vector<Mask>, TEN_BUCKET_COUNT> buffers;
        for (int bucket = 0; bucket < TEN_BUCKET_COUNT; ++bucket) {
            std::filesystem::path path = directory / indexed_name("occ-t", thread, bucket, ".bin");
            outputs[bucket].open(path, std::ios::binary | std::ios::trunc);
            if (!outputs[bucket]) throw std::runtime_error("could not open occurrence shard");
            buffers[bucket].reserve(TEN_BUFFER_MASKS);
        }
#pragma omp for schedule(static)
        for (std::int64_t parent_index = 0;
             parent_index < static_cast<std::int64_t>(parents.size());
             ++parent_index) {
            Mask parent = parents[parent_index];
            int emitted = 0;
            for (int representative = 0; representative < REPRESENTATIVE_COUNT; ++representative) {
                Mask bit = Mask{1} << representative;
                if ((parent & bit) != 0) continue;
                Mask child = canonical_mask(parent | bit, rotations);
                int bucket = static_cast<int>(splitmix_nine(child) & (TEN_BUCKET_COUNT - 1));
                buffers[bucket].push_back(child);
                if (buffers[bucket].size() == TEN_BUFFER_MASKS) {
                    flush_masks(outputs[bucket], buffers[bucket]);
                }
                ++emitted;
                ++thread_counts[thread];
                fingerprint_add(thread_fingerprints[thread], child);
            }
            if (emitted != 53) throw std::runtime_error("wrong size-ten child count");
        }
        for (int bucket = 0; bucket < TEN_BUCKET_COUNT; ++bucket) {
            flush_masks(outputs[bucket], buffers[bucket]);
        }
    }
    std::uint64_t occurrences = 0;
    std::array<std::uint64_t, 4> fingerprint{};
    for (int thread = 0; thread < actual_threads; ++thread) {
        occurrences += thread_counts[thread];
        for (int index = 0; index < 4; ++index) {
            fingerprint[index] += thread_fingerprints[thread][index];
        }
    }
    if (occurrences != SIZE_TEN_OCCURRENCES) throw std::runtime_error("wrong occurrence total");
    std::ofstream summary(summary_path);
    summary << "threads=" << actual_threads << '\n'
            << "size_nine_parent_orbits=" << parents.size() << '\n'
            << "children_per_parent=53\n"
            << "extension_occurrences=" << occurrences << '\n'
            << "occurrence_bytes=" << occurrences * sizeof(Mask) << '\n'
            << "occurrence_fingerprint=" << fingerprint_string(fingerprint) << '\n';
    if (!summary) throw std::runtime_error("could not write emit summary");
    double seconds = std::chrono::duration<double>(
        std::chrono::steady_clock::now() - started
    ).count();
    std::cout << "emit occurrences=" << occurrences << " fingerprint="
              << fingerprint_string(fingerprint) << " seconds=" << std::setprecision(12)
              << seconds << " rss_kib=" << maximum_resident_kib_ten() << '\n';
}

void merge_size_ten(
    int threads,
    int emitter_threads,
    const std::filesystem::path& directory,
    const std::filesystem::path& summary_path
) {
    auto started = std::chrono::steady_clock::now();
    omp_set_dynamic(0);
    omp_set_num_threads(threads);
    std::vector<Mode> reps = representatives();
    auto lookup = representative_lookup(reps);
    auto rotations = rotation_indices(reps, lookup);
    std::array<std::uint64_t, TEN_BUCKET_COUNT> occurrence_counts{};
    std::array<std::uint64_t, TEN_BUCKET_COUNT> unique_counts{};
    std::array<std::array<std::uint64_t, 4>, TEN_BUCKET_COUNT> fingerprints{};
#pragma omp parallel for schedule(dynamic, 1)
    for (int bucket = 0; bucket < TEN_BUCKET_COUNT; ++bucket) {
        std::uint64_t bytes = 0;
        for (int thread = 0; thread < emitter_threads; ++thread) {
            std::filesystem::path path = directory / indexed_name("occ-t", thread, bucket, ".bin");
            std::uintmax_t size = std::filesystem::file_size(path);
            if (size % sizeof(Mask) != 0) throw std::runtime_error("misaligned occurrence shard");
            bytes += size;
        }
        std::vector<Mask> values;
        values.reserve(bytes / sizeof(Mask));
        for (int thread = 0; thread < emitter_threads; ++thread) {
            std::filesystem::path path = directory / indexed_name("occ-t", thread, bucket, ".bin");
            std::vector<Mask> part = read_binary_ten(path);
            values.insert(values.end(), part.begin(), part.end());
        }
        occurrence_counts[bucket] = values.size();
        std::sort(values.begin(), values.end());
        values.erase(std::unique(values.begin(), values.end()), values.end());
        for (Mask support : values) {
            if (std::popcount(support) != 10
                || static_cast<int>(splitmix_nine(support) & (TEN_BUCKET_COUNT - 1)) != bucket
                || canonical_mask(support, rotations) != support) {
                throw std::runtime_error("invalid merged size-ten mask");
            }
            fingerprint_add(fingerprints[bucket], support);
        }
        unique_counts[bucket] = values.size();
        write_binary_ten(directory / indexed_name("unique-b", bucket, 0, ".bin"), values);
    }
    std::uint64_t occurrences = 0;
    std::uint64_t unique = 0;
    std::array<std::uint64_t, 4> fingerprint{};
    for (int bucket = 0; bucket < TEN_BUCKET_COUNT; ++bucket) {
        occurrences += occurrence_counts[bucket];
        unique += unique_counts[bucket];
        for (int index = 0; index < 4; ++index) fingerprint[index] += fingerprints[bucket][index];
    }
    if (occurrences != SIZE_TEN_OCCURRENCES) throw std::runtime_error("merge occurrence mismatch");
    std::ofstream summary(summary_path);
    summary << "extension_occurrences=" << occurrences << '\n'
            << "unique_canonical_orbits=" << unique << '\n'
            << "duplicate_occurrences=" << occurrences - unique << '\n'
            << "canonical_fingerprint=" << fingerprint_string(fingerprint) << '\n'
            << "bucket_occurrence_counts=";
    for (int bucket = 0; bucket < TEN_BUCKET_COUNT; ++bucket) {
        if (bucket != 0) summary << ',';
        summary << occurrence_counts[bucket];
    }
    summary << '\n' << "bucket_unique_counts=";
    for (int bucket = 0; bucket < TEN_BUCKET_COUNT; ++bucket) {
        if (bucket != 0) summary << ',';
        summary << unique_counts[bucket];
    }
    summary << '\n';
    if (!summary) throw std::runtime_error("could not write merge summary");
    double seconds = std::chrono::duration<double>(
        std::chrono::steady_clock::now() - started
    ).count();
    std::cout << "merge occurrences=" << occurrences << " unique=" << unique
              << " fingerprint=" << fingerprint_string(fingerprint)
              << " seconds=" << std::setprecision(12) << seconds
              << " rss_kib=" << maximum_resident_kib_ten() << '\n';
}

struct TenPlanarity {
    NineReason classic;
    NineReason directed;
};

TenPlanarity planarity_ten(
    Mask support,
    const std::vector<Mode>& reps,
    const std::map<Mode, int>& lookup,
    const std::vector<Triad>& triads
) {
    std::vector<Mode> signed_modes = signed_modes_for_support(support, reps);
    if (signed_modes.size() != 20) throw std::runtime_error("wrong signed size-ten support");
    std::array<unsigned short, OUTPUT_COUNT> counts{};
    std::array<Mode, OUTPUT_COUNT> first_left{};
    std::array<Mode, OUTPUT_COUNT> first_right{};
    std::array<unsigned short, 210> touched{};
    int touched_count = 0;
    for (int left_index = 0; left_index < static_cast<int>(signed_modes.size()); ++left_index) {
        for (int right_index = left_index; right_index < static_cast<int>(signed_modes.size()); ++right_index) {
            Mode left = signed_modes[left_index];
            Mode right = signed_modes[right_index];
            int index = output_index(add(left, right));
            if (counts[index] == 0) {
                if (touched_count >= static_cast<int>(touched.size())) {
                    throw std::runtime_error("too many touched outputs");
                }
                touched[touched_count++] = static_cast<unsigned short>(index);
                first_left[index] = left;
                first_right[index] = right;
            }
            ++counts[index];
        }
    }
    std::array<Mode, REPRESENTATIVE_COUNT> classic_labels{};
    std::array<Mode, REPRESENTATIVE_COUNT> directed_labels{};
    Mask classic_labeled = 0;
    Mask directed_labeled = 0;
    bool classic_conflict = false;
    bool directed_conflict = false;
    auto label = [&](int representative, Mode normal, bool directed) {
        Mask bit = Mask{1} << representative;
        Mask& labeled = directed ? directed_labeled : classic_labeled;
        auto& labels = directed ? directed_labels : classic_labels;
        bool& conflict = directed ? directed_conflict : classic_conflict;
        if ((labeled & bit) != 0 && labels[representative] != normal) conflict = true;
        labeled |= bit;
        labels[representative] = normal;
    };
    for (int touched_index = 0; touched_index < touched_count; ++touched_index) {
        int index = touched[touched_index];
        if (counts[index] != 1) continue;
        Mode left = first_left[index];
        Mode right = first_right[index];
        Mode output = add(left, right);
        if (is_zero(output) || signed_contains(output, support, lookup)
            || is_zero(cross(left, right))) {
            continue;
        }
        int left_length = norm_squared(left);
        int right_length = norm_squared(right);
        int output_length = norm_squared(output);
        bool force_left = left_length != right_length && left_length != output_length;
        bool force_right = right_length != left_length && right_length != output_length;
        Mode normal = primitive(cross(canonical(left), canonical(right)));
        int left_rep = lookup.at(canonical(left));
        int right_rep = lookup.at(canonical(right));
        if (force_left && force_right) {
            label(left_rep, normal, false);
            label(right_rep, normal, false);
        }
        if (force_left) label(left_rep, normal, true);
        if (force_right) label(right_rep, normal, true);
    }
    auto finish = [&](bool conflict, Mask labeled, const auto& labels) {
        if (conflict) return NineReason::Conflict;
        for (const Triad& triad : triads) {
            if ((triad.mask & support) != triad.mask) continue;
            std::set<int> shells;
            for (Mode mode : triad.modes) shells.insert(norm_squared(mode));
            if (shells.size() == 1) continue;
            Mode normal = primitive(cross(triad.modes[0], triad.modes[1]));
            int forced = 0;
            for (int representative : triad.representative_indices) {
                Mask bit = Mask{1} << representative;
                forced += (labeled & bit) != 0 && labels[representative] == normal;
            }
            if (forced < 2) return NineReason::Unresolved;
        }
        return NineReason::AllTriadsZero;
    };
    return {
        finish(classic_conflict, classic_labeled, classic_labels),
        finish(directed_conflict, directed_labeled, directed_labels),
    };
}

int rank_ten(Mask support, const std::vector<Mode>& reps) {
    std::vector<int> indices = decode_ten(support);
    if (indices.size() != 10) throw std::runtime_error("wrong support size in rank");
    Mode first = reps[indices[0]];
    bool rank_one = true;
    for (int index : indices) rank_one = rank_one && is_zero(cross(first, reps[index]));
    if (rank_one) return 1;
    for (int first_index = 0; first_index < 8; ++first_index) {
        for (int second_index = first_index + 1; second_index < 9; ++second_index) {
            for (int third_index = second_index + 1; third_index < 10; ++third_index) {
                if (determinant(
                        reps[indices[first_index]],
                        reps[indices[second_index]],
                        reps[indices[third_index]]
                    ) != 0) {
                    return 3;
                }
            }
        }
    }
    return 2;
}

bool populated_edge_ten(
    Mask support,
    const std::vector<Mode>& reps,
    const std::map<Mode, int>& lookup
) {
    if (rank_ten(support, reps) != 3) return false;
    std::vector<Mode> points = signed_modes_for_support(support, reps);
    std::array<unsigned short, OUTPUT_COUNT> counts{};
    std::array<Mode, OUTPUT_COUNT> first_left{};
    std::array<Mode, OUTPUT_COUNT> first_right{};
    std::array<unsigned short, 210> touched{};
    int touched_count = 0;
    for (int left_index = 0; left_index < static_cast<int>(points.size()); ++left_index) {
        for (int right_index = left_index; right_index < static_cast<int>(points.size()); ++right_index) {
            Mode left = points[left_index];
            Mode right = points[right_index];
            int index = output_index(add(left, right));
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
        int index = touched[touched_index];
        if (counts[index] != 1) continue;
        Mode left = first_left[index];
        Mode right = first_right[index];
        Mode output = add(left, right);
        if (is_zero(output) || signed_contains(output, support, lookup)
            || is_zero(cross(left, right))) {
            continue;
        }
        std::set<int> lengths{norm_squared(left), norm_squared(right), norm_squared(output)};
        if (lengths.size() != 3 || !nearest_hull_edge_nine(left, right, points)) continue;
        eligible[left].push_back(right);
        eligible[right].push_back(left);
    }
    for (const auto& [vertex, endpoints] : eligible) {
        for (int first = 0; first < static_cast<int>(endpoints.size()) - 1; ++first) {
            for (int second = first + 1; second < static_cast<int>(endpoints.size()); ++second) {
                if (determinant(vertex, endpoints[first], endpoints[second]) != 0) return true;
            }
        }
    }
    return false;
}

struct TenClassCounts {
    std::uint64_t orbits = 0;
    std::uint64_t weighted = 0;
    std::array<std::uint64_t, 4> labeled_fingerprint{};
    std::array<std::uint64_t, 4> canonical_fingerprint{};
    std::array<std::uint64_t, 4> classic{};
    std::array<std::uint64_t, 4> directed{};
    std::array<std::uint64_t, 4> ranks{};
    std::array<std::array<std::uint64_t, 4>, 4> classic_by_rank{};
    std::array<std::array<std::uint64_t, 4>, 4> directed_by_rank{};
    std::array<std::uint64_t, 25> orbit_sizes{};
    std::array<std::uint64_t, 4> frontier_ranks{};
    std::array<std::uint64_t, 25> frontier_orbit_sizes{};
    std::uint64_t populated_edge = 0;
    Mask rank_three_all_zero_example = std::numeric_limits<Mask>::max();
};

void add_class_counts(TenClassCounts& total, const TenClassCounts& part) {
    total.orbits += part.orbits;
    total.weighted += part.weighted;
    total.populated_edge += part.populated_edge;
    total.rank_three_all_zero_example = std::min(
        total.rank_three_all_zero_example, part.rank_three_all_zero_example
    );
    for (int index = 0; index < 4; ++index) {
        total.labeled_fingerprint[index] += part.labeled_fingerprint[index];
        total.canonical_fingerprint[index] += part.canonical_fingerprint[index];
        total.classic[index] += part.classic[index];
        total.directed[index] += part.directed[index];
        total.ranks[index] += part.ranks[index];
        total.frontier_ranks[index] += part.frontier_ranks[index];
        for (int reason = 0; reason < 4; ++reason) {
            total.classic_by_rank[index][reason] += part.classic_by_rank[index][reason];
            total.directed_by_rank[index][reason] += part.directed_by_rank[index][reason];
        }
    }
    for (int index = 0; index < 25; ++index) {
        total.orbit_sizes[index] += part.orbit_sizes[index];
        total.frontier_orbit_sizes[index] += part.frontier_orbit_sizes[index];
    }
}

void classify_size_ten(
    int threads,
    const std::filesystem::path& directory,
    const std::filesystem::path& frontier_path,
    const std::filesystem::path& summary_path
) {
    auto started = std::chrono::steady_clock::now();
    omp_set_dynamic(0);
    omp_set_num_threads(threads);
    std::vector<Mode> reps = representatives();
    auto lookup = representative_lookup(reps);
    auto rotations = rotation_indices(reps, lookup);
    std::vector<Triad> triads = ambient_triads(reps, lookup);
    std::array<TenClassCounts, TEN_BUCKET_COUNT> bucket_counts{};
    std::array<std::vector<Mask>, TEN_BUCKET_COUNT> bucket_frontiers;
#pragma omp parallel for schedule(dynamic, 1)
    for (int bucket = 0; bucket < TEN_BUCKET_COUNT; ++bucket) {
        std::vector<Mask> supports = read_binary_ten(
            directory / indexed_name("unique-b", bucket, 0, ".bin")
        );
        TenClassCounts& counts = bucket_counts[bucket];
        std::vector<Mask>& frontier = bucket_frontiers[bucket];
        frontier.reserve(supports.size() / 1000 + 1024);
        for (Mask support : supports) {
            if (std::popcount(support) != 10 || canonical_mask(support, rotations) != support) {
                throw std::runtime_error("invalid support during classification");
            }
            std::array<Mask, 24> images{};
            for (int rotation = 0; rotation < 24; ++rotation) {
                images[rotation] = rotate_mask(support, rotation, rotations);
            }
            std::sort(images.begin(), images.end());
            auto unique_end = std::unique(images.begin(), images.end());
            int orbit_size_value = static_cast<int>(unique_end - images.begin());
            if (images[0] != support || 24 % orbit_size_value != 0) {
                throw std::runtime_error("invalid orbit during classification");
            }
            ++counts.orbits;
            counts.weighted += orbit_size_value;
            ++counts.orbit_sizes[orbit_size_value];
            fingerprint_add(counts.canonical_fingerprint, support);
            for (auto image = images.begin(); image != unique_end; ++image) {
                fingerprint_add(counts.labeled_fingerprint, *image);
            }
            int rank = rank_ten(support, reps);
            TenPlanarity reasons = planarity_ten(support, reps, lookup, triads);
            ++counts.ranks[rank];
            ++counts.classic[static_cast<int>(reasons.classic)];
            ++counts.directed[static_cast<int>(reasons.directed)];
            ++counts.classic_by_rank[rank][static_cast<int>(reasons.classic)];
            ++counts.directed_by_rank[rank][static_cast<int>(reasons.directed)];
            if (rank == 3 && reasons.directed == NineReason::AllTriadsZero) {
                counts.rank_three_all_zero_example = std::min(
                    counts.rank_three_all_zero_example, support
                );
            }
            if (reasons.classic == NineReason::Conflict
                && populated_edge_ten(support, reps, lookup)) {
                ++counts.populated_edge;
            }
            if (reasons.directed == NineReason::Unresolved) {
                frontier.push_back(support);
                ++counts.frontier_ranks[rank];
                ++counts.frontier_orbit_sizes[orbit_size_value];
            }
        }
    }
    TenClassCounts total;
    std::vector<Mask> frontier;
    for (int bucket = 0; bucket < TEN_BUCKET_COUNT; ++bucket) {
        add_class_counts(total, bucket_counts[bucket]);
        frontier.insert(frontier.end(), bucket_frontiers[bucket].begin(), bucket_frontiers[bucket].end());
    }
    std::sort(frontier.begin(), frontier.end());
    if (std::adjacent_find(frontier.begin(), frontier.end()) != frontier.end()) {
        throw std::runtime_error("duplicate frontier mask");
    }
    std::array<std::uint64_t, 4> frontier_fingerprint{};
    std::ofstream frontier_output(frontier_path);
    for (Mask support : frontier) {
        frontier_output << support << '\n';
        fingerprint_add(frontier_fingerprint, support);
    }
    if (!frontier_output) throw std::runtime_error("could not write frontier");
    std::uint64_t orbit_sum = 0;
    for (int size = 1; size < 25; ++size) orbit_sum += size * total.orbit_sizes[size];
    if (orbit_sum != total.weighted) throw std::runtime_error("weighted orbit identity failed");
    std::ofstream summary(summary_path);
    summary << "raw_orbits=" << total.orbits << '\n'
            << "weighted_raw_supports=" << total.weighted << '\n'
            << "canonical_fingerprint=" << fingerprint_string(total.canonical_fingerprint) << '\n'
            << "labeled_fingerprint=" << fingerprint_string(total.labeled_fingerprint) << '\n'
            << "classic_conflict=" << total.classic[static_cast<int>(NineReason::Conflict)] << '\n'
            << "classic_all_zero=" << total.classic[static_cast<int>(NineReason::AllTriadsZero)] << '\n'
            << "classic_unresolved=" << total.classic[static_cast<int>(NineReason::Unresolved)] << '\n'
            << "directed_conflict=" << total.directed[static_cast<int>(NineReason::Conflict)] << '\n'
            << "directed_all_zero=" << total.directed[static_cast<int>(NineReason::AllTriadsZero)] << '\n'
            << "directed_unresolved=" << total.directed[static_cast<int>(NineReason::Unresolved)] << '\n'
            << "populated_edge_conflict=" << total.populated_edge << '\n'
            << "rank_one=" << total.ranks[1] << '\n'
            << "rank_two=" << total.ranks[2] << '\n'
            << "rank_three=" << total.ranks[3] << '\n'
            << "rank_three_all_zero_example=" << total.rank_three_all_zero_example << '\n'
            << "frontier_orbits=" << frontier.size() << '\n'
            << "frontier_fingerprint=" << fingerprint_string(frontier_fingerprint) << '\n'
            << "frontier_rank_one=" << total.frontier_ranks[1] << '\n'
            << "frontier_rank_two=" << total.frontier_ranks[2] << '\n'
            << "frontier_rank_three=" << total.frontier_ranks[3] << '\n';
    for (int size : {1, 2, 3, 4, 6, 8, 12, 24}) {
        summary << "orbit_size_" << size << '=' << total.orbit_sizes[size] << '\n'
                << "frontier_orbit_size_" << size << '=' << total.frontier_orbit_sizes[size] << '\n';
    }
    for (int rank = 1; rank <= 3; ++rank) {
        summary << "rank_" << rank << "_classic_conflict="
                << total.classic_by_rank[rank][static_cast<int>(NineReason::Conflict)] << '\n'
                << "rank_" << rank << "_classic_all_zero="
                << total.classic_by_rank[rank][static_cast<int>(NineReason::AllTriadsZero)] << '\n'
                << "rank_" << rank << "_classic_unresolved="
                << total.classic_by_rank[rank][static_cast<int>(NineReason::Unresolved)] << '\n'
                << "rank_" << rank << "_directed_conflict="
                << total.directed_by_rank[rank][static_cast<int>(NineReason::Conflict)] << '\n'
                << "rank_" << rank << "_directed_all_zero="
                << total.directed_by_rank[rank][static_cast<int>(NineReason::AllTriadsZero)] << '\n'
                << "rank_" << rank << "_directed_unresolved="
                << total.directed_by_rank[rank][static_cast<int>(NineReason::Unresolved)] << '\n';
    }
    if (!summary) throw std::runtime_error("could not write classification summary");
    double seconds = std::chrono::duration<double>(
        std::chrono::steady_clock::now() - started
    ).count();
    std::cout << "classify orbits=" << total.orbits << " weighted=" << total.weighted
              << " frontier=" << frontier.size() << " seconds=" << std::setprecision(12)
              << seconds << " rss_kib=" << maximum_resident_kib_ten() << '\n';
}

void small_oracle(int limit, const std::filesystem::path& output_path) {
    if (limit < 10 || limit > REPRESENTATIVE_COUNT) throw std::runtime_error("invalid oracle limit");
    std::vector<Mode> reps = representatives();
    auto lookup = representative_lookup(reps);
    std::vector<Triad> triads = ambient_triads(reps, lookup);
    auto requirements = pair_requirements(reps, lookup);
    auto rotations = rotation_indices(reps, lookup);
    std::vector<Mask> raw_nine;
    std::vector<Mask> direct_ten;
    std::array<int, 10> chosen{};
    std::function<void(int, int, int, std::vector<Mask>&)> enumerate =
        [&](int offset, int depth, int target, std::vector<Mask>& output) {
            if (depth == target) {
                Mask support = 0;
                for (int index = 0; index < target; ++index) support |= Mask{1} << chosen[index];
                if (raw_ten(support, reps, lookup, triads, requirements)) output.push_back(support);
                return;
            }
            int remaining = target - depth;
            for (int index = offset; index <= limit - remaining; ++index) {
                chosen[depth] = index;
                enumerate(index + 1, depth + 1, target, output);
            }
    };
    enumerate(0, 0, 9, raw_nine);
    enumerate(0, 0, 10, direct_ten);
    std::sort(raw_nine.begin(), raw_nine.end());
    std::sort(direct_ten.begin(), direct_ten.end());
    std::vector<Mask> generated;
    for (Mask parent : raw_nine) {
        for (int index = 0; index < limit; ++index) {
            Mask bit = Mask{1} << index;
            if ((parent & bit) == 0) generated.push_back(parent | bit);
        }
    }
    std::sort(generated.begin(), generated.end());
    generated.erase(std::unique(generated.begin(), generated.end()), generated.end());
    if (generated != direct_ten) throw std::runtime_error("labeled small oracle mismatch");
    std::vector<Mask> direct_orbits;
    std::vector<Mask> generated_orbits;
    for (Mask support : direct_ten) direct_orbits.push_back(canonical_mask(support, rotations));
    for (Mask support : generated) generated_orbits.push_back(canonical_mask(support, rotations));
    std::sort(direct_orbits.begin(), direct_orbits.end());
    direct_orbits.erase(std::unique(direct_orbits.begin(), direct_orbits.end()), direct_orbits.end());
    std::sort(generated_orbits.begin(), generated_orbits.end());
    generated_orbits.erase(std::unique(generated_orbits.begin(), generated_orbits.end()), generated_orbits.end());
    if (direct_orbits != generated_orbits) throw std::runtime_error("canonical small oracle mismatch");
    std::ofstream output(output_path);
    output << "representative_limit=" << limit << '\n'
           << "raw_size_nine_parents=" << raw_nine.size() << '\n'
           << "direct_raw_size_ten=" << direct_ten.size() << '\n'
           << "generated_raw_size_ten=" << generated.size() << '\n'
           << "canonical_size_ten_orbits=" << direct_orbits.size() << '\n';
    if (!output) throw std::runtime_error("could not write oracle output");
    std::cout << "oracle limit=" << limit << " raw9=" << raw_nine.size()
              << " raw10=" << direct_ten.size() << " orbits=" << direct_orbits.size() << '\n';
}

int main(int argc, char** argv) {
    try {
        if (argc < 2) throw std::runtime_error("missing command");
        std::string command = argv[1];
        if (command == "parity" && argc == 3) {
            parity_loophole(argv[2]);
        } else if (command == "size9" && argc == 5) {
            build_size_nine_orbits(std::stoi(argv[2]), argv[3], argv[4]);
        } else if (command == "emit" && argc == 6) {
            emit_size_ten(std::stoi(argv[2]), argv[3], argv[4], argv[5]);
        } else if (command == "merge" && argc == 6) {
            merge_size_ten(std::stoi(argv[2]), std::stoi(argv[3]), argv[4], argv[5]);
        } else if (command == "classify" && argc == 6) {
            classify_size_ten(std::stoi(argv[2]), argv[3], argv[4], argv[5]);
        } else if (command == "oracle" && argc == 4) {
            small_oracle(std::stoi(argv[2]), argv[3]);
        } else {
            throw std::runtime_error(
                "usage: parity OUT | size9 THREADS OUT SUMMARY | "
                "emit THREADS SIZE9 DIR SUMMARY | merge THREADS EMITTER_THREADS DIR SUMMARY | "
                "classify THREADS DIR FRONTIER SUMMARY | oracle LIMIT OUT"
            );
        }
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
    return 0;
}
