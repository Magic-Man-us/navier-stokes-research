#include <algorithm>
#include <array>
#include <atomic>
#include <cfloat>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <utility>
#include <vector>

#include <omp.h>

namespace {

constexpr std::int64_t kFixedScale = INT64_C(4503599627370496);
constexpr std::int64_t kBoundScale = INT64_C(1152921504606846976);
constexpr std::size_t kAmbientCoordinates = 14244;
constexpr std::size_t kFreeCoordinates = 14240;
constexpr std::size_t kRepresentatives = 3561;
constexpr std::size_t kHeadRepresentatives = 447;
constexpr std::array<std::size_t, 4> kFixedCoordinates = {0, 90, 1745, 1744};

struct Interval {
    long double lower;
    long double upper;
};

struct ComplexInterval {
    Interval real;
    Interval imaginary;
};

using ComplexVector = std::array<ComplexInterval, 3>;

struct Mode {
    int first;
    int second;
    int third;

    bool operator==(const Mode&) const = default;
};

struct CenterRow {
    Mode mode;
    ComplexVector coefficient;
};

struct DirectionRow {
    std::size_t coordinate;
    Mode mode;
    ComplexVector positive;
};

struct Scalars {
    Interval volume;
    Interval enstrophy;
    Interval dissipation;
    Interval stretching;
};

struct ModeHash {
    std::size_t operator()(const Mode& mode) const noexcept {
        const auto first = static_cast<std::uint64_t>(mode.first + 64);
        const auto second = static_cast<std::uint64_t>(mode.second + 64);
        const auto third = static_cast<std::uint64_t>(mode.third + 64);
        return static_cast<std::size_t>((first << 16U) ^ (second << 8U) ^ third);
    }
};

long double downward(long double value) {
    return std::nextafterl(value, -std::numeric_limits<long double>::infinity());
}

long double upward(long double value) {
    return std::nextafterl(value, std::numeric_limits<long double>::infinity());
}

Interval point(long double value) {
    return {value, value};
}

Interval add(Interval left, Interval right) {
    return {downward(left.lower + right.lower), upward(left.upper + right.upper)};
}

Interval negate(Interval value) {
    return {-value.upper, -value.lower};
}

Interval subtract(Interval left, Interval right) {
    return add(left, negate(right));
}

Interval multiply(Interval left, Interval right) {
    const std::array<long double, 4> products = {
        left.lower * right.lower,
        left.lower * right.upper,
        left.upper * right.lower,
        left.upper * right.upper,
    };
    const auto [minimum, maximum] = std::minmax_element(products.begin(), products.end());
    return {downward(*minimum), upward(*maximum)};
}

Interval divide(Interval numerator, Interval denominator) {
    if (!(denominator.lower > 0.0L)) {
        throw std::runtime_error("an interval denominator is not strictly positive");
    }
    const Interval reciprocal = {
        downward(1.0L / denominator.upper),
        upward(1.0L / denominator.lower),
    };
    return multiply(numerator, reciprocal);
}

Interval scale(Interval value, long double factor) {
    return multiply(value, point(factor));
}

ComplexInterval complex_zero() {
    return {point(0.0L), point(0.0L)};
}

ComplexVector vector_zero() {
    return {complex_zero(), complex_zero(), complex_zero()};
}

ComplexInterval complex_add(ComplexInterval left, ComplexInterval right) {
    return {add(left.real, right.real), add(left.imaginary, right.imaginary)};
}

ComplexInterval complex_subtract(ComplexInterval left, ComplexInterval right) {
    return {subtract(left.real, right.real), subtract(left.imaginary, right.imaginary)};
}

ComplexInterval complex_multiply(ComplexInterval left, ComplexInterval right) {
    return {
        subtract(multiply(left.real, right.real), multiply(left.imaginary, right.imaginary)),
        add(multiply(left.real, right.imaginary), multiply(left.imaginary, right.real)),
    };
}

ComplexInterval conjugate(ComplexInterval value) {
    return {value.real, negate(value.imaginary)};
}

ComplexInterval multiply_by_i(ComplexInterval value) {
    return {negate(value.imaginary), value.real};
}

ComplexInterval complex_scale(ComplexInterval value, long double factor) {
    return {scale(value.real, factor), scale(value.imaginary, factor)};
}

ComplexVector vector_add(ComplexVector left, const ComplexVector& right) {
    for (std::size_t component = 0; component < 3; ++component) {
        left[component] = complex_add(left[component], right[component]);
    }
    return left;
}

ComplexVector vector_scale(ComplexVector value, long double factor) {
    for (ComplexInterval& component : value) {
        component = complex_scale(component, factor);
    }
    return value;
}

ComplexVector vector_divide(ComplexVector value, Interval denominator) {
    for (ComplexInterval& component : value) {
        component = {
            divide(component.real, denominator),
            divide(component.imaginary, denominator),
        };
    }
    return value;
}

ComplexVector vector_conjugate(ComplexVector value) {
    for (ComplexInterval& component : value) {
        component = conjugate(component);
    }
    return value;
}

ComplexVector cross(const ComplexVector& left, const ComplexVector& right) {
    return {
        complex_subtract(
            complex_multiply(left[1], right[2]), complex_multiply(left[2], right[1])),
        complex_subtract(
            complex_multiply(left[2], right[0]), complex_multiply(left[0], right[2])),
        complex_subtract(
            complex_multiply(left[0], right[1]), complex_multiply(left[1], right[0])),
    };
}

ComplexVector curl(const Mode& mode, const ComplexVector& value) {
    ComplexVector result = {
        complex_subtract(
            complex_scale(value[2], static_cast<long double>(mode.second)),
            complex_scale(value[1], static_cast<long double>(mode.third))),
        complex_subtract(
            complex_scale(value[0], static_cast<long double>(mode.third)),
            complex_scale(value[2], static_cast<long double>(mode.first))),
        complex_subtract(
            complex_scale(value[1], static_cast<long double>(mode.first)),
            complex_scale(value[0], static_cast<long double>(mode.second))),
    };
    for (ComplexInterval& component : result) {
        component = multiply_by_i(component);
    }
    return result;
}

Interval real_conjugate_dot(const ComplexVector& left, const ComplexVector& right) {
    ComplexInterval total = complex_zero();
    for (std::size_t component = 0; component < 3; ++component) {
        total = complex_add(total, complex_multiply(conjugate(left[component]), right[component]));
    }
    return total.real;
}

int squared_length(const Mode& mode) {
    return mode.first * mode.first + mode.second * mode.second + mode.third * mode.third;
}

Mode negative(const Mode& mode) {
    return {-mode.first, -mode.second, -mode.third};
}

Mode add_modes(const Mode& left, const Mode& right) {
    return {left.first + right.first, left.second + right.second, left.third + right.third};
}

Mode subtract_modes(const Mode& left, const Mode& right) {
    return {left.first - right.first, left.second - right.second, left.third - right.third};
}

Interval fixed_interval(std::int64_t lower, std::int64_t upper, std::int64_t scale_value) {
    if (lower > upper || scale_value != kFixedScale) {
        throw std::runtime_error("a fixed interval row is malformed");
    }
    const long double denominator = static_cast<long double>(scale_value);
    return {
        static_cast<long double>(lower) / denominator,
        static_cast<long double>(upper) / denominator,
    };
}

ComplexVector read_coefficient(std::istream& stream, std::int64_t scale_value) {
    ComplexVector coefficient = vector_zero();
    for (std::size_t component = 0; component < 3; ++component) {
        std::int64_t real_lower = 0;
        std::int64_t real_upper = 0;
        std::int64_t imaginary_lower = 0;
        std::int64_t imaginary_upper = 0;
        stream >> real_lower >> real_upper >> imaginary_lower >> imaginary_upper;
        coefficient[component] = {
            fixed_interval(real_lower, real_upper, scale_value),
            fixed_interval(imaginary_lower, imaginary_upper, scale_value),
        };
    }
    if (!stream) {
        throw std::runtime_error("a fixed coefficient row is truncated");
    }
    return coefficient;
}

std::vector<CenterRow> read_center(const std::string& path) {
    std::ifstream stream(path);
    std::int64_t scale_value = 0;
    std::size_t count = 0;
    stream >> scale_value >> count;
    if (!stream || scale_value != kFixedScale || count != kRepresentatives) {
        throw std::runtime_error("the fixed center header drifted");
    }
    std::vector<CenterRow> result;
    result.reserve(2 * count);
    for (std::size_t row = 0; row < count; ++row) {
        Mode mode{};
        stream >> mode.first >> mode.second >> mode.third;
        const ComplexVector coefficient = read_coefficient(stream, scale_value);
        result.push_back({mode, coefficient});
        result.push_back({negative(mode), vector_conjugate(coefficient)});
    }
    return result;
}

std::vector<DirectionRow> read_directions(const std::string& path) {
    std::ifstream stream(path);
    std::int64_t scale_value = 0;
    std::size_t count = 0;
    stream >> scale_value >> count;
    if (!stream || scale_value != kFixedScale || count != kAmbientCoordinates) {
        throw std::runtime_error("the fixed direction header drifted");
    }
    std::vector<DirectionRow> result(count);
    for (std::size_t row = 0; row < count; ++row) {
        std::size_t coordinate = 0;
        Mode mode{};
        stream >> coordinate >> mode.first >> mode.second >> mode.third;
        const ComplexVector coefficient = read_coefficient(stream, scale_value);
        if (coordinate >= count) {
            throw std::runtime_error("a direction coordinate is out of range");
        }
        result[coordinate] = {coordinate, mode, coefficient};
    }
    return result;
}

Scalars read_scalars(const std::string& path) {
    std::ifstream stream(path);
    std::int64_t scale_value = 0;
    std::size_t count = 0;
    stream >> scale_value >> count;
    if (!stream || scale_value != kFixedScale || count != 4) {
        throw std::runtime_error("the fixed scalar header drifted");
    }
    std::unordered_map<std::string, Interval> rows;
    for (std::size_t row = 0; row < count; ++row) {
        std::string name;
        std::int64_t lower = 0;
        std::int64_t upper = 0;
        stream >> name >> lower >> upper;
        rows.emplace(name, fixed_interval(lower, upper, scale_value));
    }
    return {rows.at("volume"), rows.at("enstrophy"), rows.at("dissipation"), rows.at("stretching")};
}

using FieldIndex = std::unordered_map<Mode, std::size_t, ModeHash>;

FieldIndex field_index(const std::vector<CenterRow>& rows) {
    FieldIndex result;
    result.reserve(2 * rows.size());
    for (std::size_t index = 0; index < rows.size(); ++index) {
        if (!result.emplace(rows[index].mode, index).second) {
            throw std::runtime_error("the signed center contains a duplicate mode");
        }
    }
    return result;
}

const ComplexVector* lookup(
    const std::vector<CenterRow>& rows,
    const FieldIndex& index,
    const Mode& mode) {
    const auto found = index.find(mode);
    return found == index.end() ? nullptr : &rows[found->second].coefficient;
}

const ComplexVector* direction_lookup(const DirectionRow& direction, const Mode& mode, ComplexVector& scratch) {
    if (mode == direction.mode) {
        return &direction.positive;
    }
    if (mode == negative(direction.mode)) {
        scratch = vector_conjugate(direction.positive);
        return &scratch;
    }
    return nullptr;
}

ComplexVector linearized(
    const std::vector<CenterRow>& field,
    const FieldIndex& index,
    const DirectionRow& direction,
    const Mode& target) {
    ComplexVector total = vector_zero();
    const std::array<std::pair<Mode, ComplexVector>, 2> signed_direction = {{
        {direction.mode, direction.positive},
        {negative(direction.mode), vector_conjugate(direction.positive)},
    }};
    for (const auto& [direction_mode, direction_value] : signed_direction) {
        const Mode field_mode = subtract_modes(target, direction_mode);
        const ComplexVector* field_value = lookup(field, index, field_mode);
        if (field_value == nullptr) {
            continue;
        }
        total = vector_add(total, cross(direction_value, curl(field_mode, *field_value)));
        total = vector_add(total, cross(*field_value, curl(direction_mode, direction_value)));
    }
    return total;
}

ComplexVector linearized_directions(
    const DirectionRow& field,
    const DirectionRow& direction,
    const Mode& target) {
    ComplexVector total = vector_zero();
    const std::array<std::pair<Mode, ComplexVector>, 2> signed_direction = {{
        {direction.mode, direction.positive},
        {negative(direction.mode), vector_conjugate(direction.positive)},
    }};
    for (const auto& [direction_mode, direction_value] : signed_direction) {
        const Mode field_mode = subtract_modes(target, direction_mode);
        ComplexVector scratch = vector_zero();
        const ComplexVector* field_value = direction_lookup(field, field_mode, scratch);
        if (field_value == nullptr) {
            continue;
        }
        total = vector_add(total, cross(direction_value, curl(field_mode, *field_value)));
        total = vector_add(total, cross(*field_value, curl(direction_mode, direction_value)));
    }
    return total;
}

Interval enstrophy_mode(
    const Mode& mode,
    const ComplexVector& left,
    const ComplexVector& right) {
    return real_conjugate_dot(curl(mode, left), curl(mode, right));
}

Interval stretching_second(
    const std::vector<CenterRow>& head,
    const FieldIndex& head_index,
    const DirectionRow& left,
    const DirectionRow& right,
    Interval volume) {
    Interval total = point(0.0L);
    const std::array<std::pair<Mode, ComplexVector>, 2> signed_left = {{
        {left.mode, left.positive},
        {negative(left.mode), vector_conjugate(left.positive)},
    }};
    const std::array<std::pair<Mode, ComplexVector>, 2> signed_right = {{
        {right.mode, right.positive},
        {negative(right.mode), vector_conjugate(right.positive)},
    }};
    for (const auto& [mode, value] : signed_left) {
        total = add(total, enstrophy_mode(mode, value, linearized(head, head_index, right, mode)));
    }
    for (const auto& [mode, value] : signed_right) {
        total = add(total, enstrophy_mode(mode, value, linearized(head, head_index, left, mode)));
    }
    std::array<Mode, 4> targets{};
    std::size_t target_count = 0;
    for (const auto& [left_mode, left_value] : signed_left) {
        static_cast<void>(left_value);
        for (const auto& [right_mode, right_value] : signed_right) {
            static_cast<void>(right_value);
            const Mode target = add_modes(left_mode, right_mode);
            bool duplicate = false;
            for (std::size_t index = 0; index < target_count; ++index) {
                duplicate = duplicate || targets[index] == target;
            }
            if (!duplicate) {
                targets[target_count++] = target;
            }
        }
    }
    for (std::size_t index = 0; index < target_count; ++index) {
        const ComplexVector* center_value = lookup(head, head_index, targets[index]);
        if (center_value == nullptr) {
            continue;
        }
        total = add(
            total,
            enstrophy_mode(
                targets[index],
                *center_value,
                linearized_directions(left, right, targets[index])));
    }
    return multiply(volume, total);
}

std::vector<ComplexVector> stretching_gradient(
    const std::vector<CenterRow>& center,
    const FieldIndex& center_index) {
    std::vector<ComplexVector> result(center.size(), vector_zero());
#pragma omp parallel for schedule(dynamic, 8)
    for (std::int64_t target_index = 0;
         target_index < static_cast<std::int64_t>(center.size());
         ++target_index) {
        const Mode target = center[static_cast<std::size_t>(target_index)].mode;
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
                        left.coefficient, static_cast<long double>(squared_length(left.mode))),
                    *right));
        }
        const ComplexVector adjoint = vector_add(adjoint_first, curl(target, adjoint_second));
        result[static_cast<std::size_t>(target_index)] = vector_add(
            nonlinear,
            vector_divide(adjoint, point(static_cast<long double>(squared_length(target)))));
    }
    return result;
}

Interval pairing_with_direction(
    const std::vector<CenterRow>& field,
    const FieldIndex& index,
    const DirectionRow& direction,
    Interval volume,
    long double field_multiplier) {
    Interval total = point(0.0L);
    const std::array<std::pair<Mode, ComplexVector>, 2> signed_direction = {{
        {direction.mode, direction.positive},
        {negative(direction.mode), vector_conjugate(direction.positive)},
    }};
    for (const auto& [mode, value] : signed_direction) {
        const ComplexVector* field_value = lookup(field, index, mode);
        if (field_value != nullptr) {
            total = add(
                total,
                enstrophy_mode(mode, value, vector_scale(*field_value, field_multiplier)));
        }
    }
    return multiply(volume, total);
}

std::vector<CenterRow> field_from_coefficients(
    const std::vector<CenterRow>& modes,
    const std::vector<ComplexVector>& coefficients) {
    if (modes.size() != coefficients.size()) {
        throw std::runtime_error("a field coefficient census drifted");
    }
    std::vector<CenterRow> result;
    result.reserve(modes.size());
    for (std::size_t index = 0; index < modes.size(); ++index) {
        result.push_back({modes[index].mode, coefficients[index]});
    }
    return result;
}

long double interval_radius(Interval value, double midpoint) {
    const long double middle = static_cast<long double>(midpoint);
    return upward(std::max(middle - value.lower, value.upper - middle));
}

float upward_float(long double value) {
    float result = static_cast<float>(value);
    if (static_cast<long double>(result) < value) {
        result = std::nextafterf(result, std::numeric_limits<float>::infinity());
    }
    return result;
}

std::int64_t upper_units(long double value) {
    const long double scaled = upward(value * static_cast<long double>(kBoundScale));
    if (!(scaled >= 0.0L) || scaled > static_cast<long double>(INT64_MAX)) {
        throw std::runtime_error("a directed bound does not fit int64");
    }
    return static_cast<std::int64_t>(std::ceil(scaled));
}

std::int64_t lower_units(long double value) {
    const long double scaled = downward(value * static_cast<long double>(kBoundScale));
    if (!(scaled > 0.0L) || scaled > static_cast<long double>(INT64_MAX)) {
        throw std::runtime_error("a positive lower bound does not fit int64");
    }
    return static_cast<std::int64_t>(std::floor(scaled));
}

struct CholeskyResult {
    bool positive;
    double minimum_diagonal;
};

CholeskyResult cholesky(std::vector<double>& matrix, std::size_t dimension) {
    std::atomic<bool> positive{true};
    double minimum_diagonal = std::numeric_limits<double>::infinity();
#pragma omp parallel shared(matrix, positive, minimum_diagonal)
    {
        for (std::size_t column = 0; column < dimension; ++column) {
#pragma omp single
            {
                double diagonal = matrix[column * dimension + column];
                for (std::size_t previous = 0; previous < column; ++previous) {
                    const double value = matrix[column * dimension + previous];
                    diagonal -= value * value;
                }
                if (!(diagonal > 0.0) || !std::isfinite(diagonal)) {
                    positive.store(false, std::memory_order_relaxed);
                    matrix[column * dimension + column] = 1.0;
                } else {
                    const double root = std::sqrt(diagonal);
                    matrix[column * dimension + column] = root;
                    minimum_diagonal = std::min(minimum_diagonal, root);
                }
            }
#pragma omp for schedule(static)
            for (std::int64_t row = static_cast<std::int64_t>(column + 1);
                 row < static_cast<std::int64_t>(dimension);
                 ++row) {
                double value = matrix[static_cast<std::size_t>(row) * dimension + column];
                for (std::size_t previous = 0; previous < column; ++previous) {
                    value -= matrix[static_cast<std::size_t>(row) * dimension + previous]
                        * matrix[column * dimension + previous];
                }
                matrix[static_cast<std::size_t>(row) * dimension + column] =
                    value / matrix[column * dimension + column];
            }
        }
    }
    return {positive.load(std::memory_order_relaxed), minimum_diagonal};
}

long double cholesky_backward_bound(const std::vector<double>& lower, std::size_t dimension) {
    std::vector<long double> column_sums(dimension, 0.0L);
#pragma omp parallel for schedule(static)
    for (std::int64_t column = 0; column < static_cast<std::int64_t>(dimension); ++column) {
        long double total = 0.0L;
        for (std::size_t row = static_cast<std::size_t>(column); row < dimension; ++row) {
            total = upward(total + std::fabs(lower[row * dimension + static_cast<std::size_t>(column)]));
        }
        column_sums[static_cast<std::size_t>(column)] = total;
    }
    long double product_infinity = 0.0L;
#pragma omp parallel for reduction(max : product_infinity) schedule(static)
    for (std::int64_t row = 0; row < static_cast<std::int64_t>(dimension); ++row) {
        long double total = 0.0L;
        for (std::size_t column = 0; column <= static_cast<std::size_t>(row); ++column) {
            const long double term = upward(
                std::fabs(lower[static_cast<std::size_t>(row) * dimension + column])
                * column_sums[column]);
            total = upward(total + term);
        }
        product_infinity = std::max(product_infinity, total);
    }
    const long double unit = std::ldexp(1.0L, -53);
    const long double mu = upward(static_cast<long double>(dimension + 1) * unit);
    const long double gamma = upward(mu / downward(1.0L - mu));
    return upward(gamma * product_infinity);
}

bool is_fixed(std::size_t coordinate) {
    return std::find(kFixedCoordinates.begin(), kFixedCoordinates.end(), coordinate)
        != kFixedCoordinates.end();
}

}  // namespace

int main(int argc, char** argv) {
    try {
        if (argc != 5) {
            throw std::runtime_error(
                "usage: b172-direct-low-block CENTER DIRECTIONS SCALARS THREADS");
        }
        if (LDBL_MANT_DIG != 64
            || std::numeric_limits<double>::radix != 2
            || std::numeric_limits<double>::digits != 53
            || !std::numeric_limits<double>::is_iec559
            || sizeof(double) != 8) {
            throw std::runtime_error("the verifier requires x87 binary long double and binary64");
        }
        const int threads = std::stoi(argv[4]);
        if (threads < 1 || threads > 32) {
            throw std::runtime_error("the thread count must lie in [1,32]");
        }
        omp_set_num_threads(threads);
        const std::vector<CenterRow> center = read_center(argv[1]);
        const std::vector<DirectionRow> directions = read_directions(argv[2]);
        const Scalars scalars = read_scalars(argv[3]);
        const FieldIndex center_index = field_index(center);
        std::vector<CenterRow> head;
        for (const CenterRow& row : center) {
            if (squared_length(row.mode) < 36) {
                head.push_back(row);
            }
        }
        if (head.size() != 2 * kHeadRepresentatives) {
            throw std::runtime_error("the head support census drifted");
        }
        const FieldIndex head_index = field_index(head);
        const std::vector<ComplexVector> gradient_coefficients =
            stretching_gradient(center, center_index);
        const std::vector<CenterRow> gradient =
            field_from_coefficients(center, gradient_coefficients);
        const FieldIndex gradient_index = field_index(gradient);
        std::vector<Interval> ds(kAmbientCoordinates);
        std::vector<Interval> de(kAmbientCoordinates);
        std::vector<Interval> dd(kAmbientCoordinates);
#pragma omp parallel for schedule(static)
        for (std::int64_t index = 0; index < static_cast<std::int64_t>(kAmbientCoordinates); ++index) {
            const DirectionRow& direction = directions[static_cast<std::size_t>(index)];
            ds[static_cast<std::size_t>(index)] = pairing_with_direction(
                gradient, gradient_index, direction, scalars.volume, 1.0L);
            de[static_cast<std::size_t>(index)] = pairing_with_direction(
                center, center_index, direction, scalars.volume, 1.0L);
            dd[static_cast<std::size_t>(index)] = scale(
                pairing_with_direction(
                    center,
                    center_index,
                    direction,
                    scalars.volume,
                    static_cast<long double>(squared_length(direction.mode))),
                2.0L);
        }
        std::vector<std::size_t> free_coordinates;
        free_coordinates.reserve(kFreeCoordinates);
        for (std::size_t coordinate = 0; coordinate < kAmbientCoordinates; ++coordinate) {
            if (!is_fixed(coordinate)) {
                free_coordinates.push_back(coordinate);
            }
        }
        if (free_coordinates.size() != kFreeCoordinates) {
            throw std::runtime_error("the free coordinate census drifted");
        }
        const std::size_t entries = kFreeCoordinates * kFreeCoordinates;
        std::vector<double> matrix(entries, 0.0);
        std::vector<float> radii(entries, 0.0F);
        const Interval inverse_s = divide(point(1.0L), scalars.stretching);
        const Interval inverse_s_squared = multiply(inverse_s, inverse_s);
        const Interval inverse_e = divide(point(1.0L), scalars.enstrophy);
        const Interval inverse_e_squared = multiply(inverse_e, inverse_e);
        const Interval inverse_d = divide(point(1.0L), scalars.dissipation);
        const Interval inverse_d_squared = multiply(inverse_d, inverse_d);
#pragma omp parallel for schedule(dynamic, 1)
        for (std::int64_t free_left = 0;
             free_left < static_cast<std::int64_t>(kFreeCoordinates);
             ++free_left) {
            const std::size_t left_coordinate = free_coordinates[static_cast<std::size_t>(free_left)];
            for (std::size_t free_right = 0;
                 free_right <= static_cast<std::size_t>(free_left);
                 ++free_right) {
                const std::size_t right_coordinate = free_coordinates[free_right];
                Interval entry = scale(
                    multiply(
                        stretching_second(
                            head,
                            head_index,
                            directions[left_coordinate],
                            directions[right_coordinate],
                            scalars.volume),
                        inverse_s),
                    -4.0L);
                entry = add(
                    entry,
                    scale(
                        multiply(multiply(ds[left_coordinate], ds[right_coordinate]), inverse_s_squared),
                        4.0L));
                entry = add(
                    entry,
                    scale(
                        multiply(multiply(de[left_coordinate], de[right_coordinate]), inverse_e_squared),
                        -3.0L));
                entry = add(
                    entry,
                    scale(
                        multiply(multiply(dd[left_coordinate], dd[right_coordinate]), inverse_d_squared),
                        -3.0L));
                if (free_right == static_cast<std::size_t>(free_left)) {
                    entry = add(entry, scale(inverse_d, 6.0L));
                    entry = add(
                        entry,
                        divide(
                            scale(inverse_e, 3.0L),
                            point(static_cast<long double>(
                                squared_length(directions[left_coordinate].mode)))));
                }
                double midpoint = static_cast<double>((entry.lower + entry.upper) / 2.0L);
                midpoint = std::max(midpoint, static_cast<double>(entry.lower));
                midpoint = std::min(midpoint, static_cast<double>(entry.upper));
                const float radius = upward_float(interval_radius(entry, midpoint));
                const std::size_t left_offset = static_cast<std::size_t>(free_left) * kFreeCoordinates
                    + free_right;
                const std::size_t right_offset = free_right * kFreeCoordinates
                    + static_cast<std::size_t>(free_left);
                matrix[left_offset] = midpoint;
                matrix[right_offset] = midpoint;
                radii[left_offset] = radius;
                radii[right_offset] = radius;
            }
        }
        long double input_error = 0.0L;
#pragma omp parallel for reduction(max : input_error) schedule(static)
        for (std::int64_t row = 0; row < static_cast<std::int64_t>(kFreeCoordinates); ++row) {
            long double row_sum = 0.0L;
            for (std::size_t column = 0; column < kFreeCoordinates; ++column) {
                row_sum = upward(
                    row_sum
                    + static_cast<long double>(
                        radii[static_cast<std::size_t>(row) * kFreeCoordinates + column]));
            }
            input_error = std::max(input_error, row_sum);
        }
        radii.clear();
        radii.shrink_to_fit();
        for (std::size_t diagonal = 0; diagonal < kFreeCoordinates; ++diagonal) {
            const std::size_t offset = diagonal * kFreeCoordinates + diagonal;
            const double unshifted = matrix[offset];
            const double shifted = unshifted - 0.25;
            if (static_cast<long double>(shifted)
                != static_cast<long double>(unshifted) - 0.25L) {
                throw std::runtime_error("the binary64 quarter shift was not exact");
            }
            matrix[offset] = shifted;
        }
        const CholeskyResult factor = cholesky(matrix, kFreeCoordinates);
        if (!factor.positive) {
            throw std::runtime_error("the shifted midpoint matrix has a nonpositive pivot");
        }
        const long double backward_error = cholesky_backward_bound(matrix, kFreeCoordinates);
        const std::int64_t input_units = upper_units(input_error);
        const std::int64_t backward_units = upper_units(backward_error);
        const std::int64_t total_units = input_units + backward_units;
        const bool proved = total_units < kBoundScale / 20;
        if (!proved) {
            throw std::runtime_error("the directed one-twentieth error budget failed");
        }
        std::cout
            << "{\n"
            << "  \"schema_version\": \"b172-directed-cholesky-v1\",\n"
            << "  \"method\": \"direct_interval_entries_then_source_owned_unblocked_cholesky\",\n"
            << "  \"no_fft\": true,\n"
            << "  \"no_blas\": true,\n"
            << "  \"long_double_mantissa_bits\": 64,\n"
            << "  \"binary64_radix\": 2,\n"
            << "  \"representatives\": 3561,\n"
            << "  \"head_representatives\": 447,\n"
            << "  \"ambient_coordinates\": 14244,\n"
            << "  \"fixed_coordinates\": [0, 90, 1745, 1744],\n"
            << "  \"free_coordinates\": 14240,\n"
            << "  \"threads\": " << threads << ",\n"
            << "  \"coefficient_scale\": 4503599627370496,\n"
            << "  \"bound_scale\": 1152921504606846976,\n"
            << "  \"shift_numerator\": 1,\n"
            << "  \"shift_denominator\": 4,\n"
            << "  \"input_error_infinity_upper_units\": " << input_units << ",\n"
            << "  \"cholesky_backward_error_upper_units\": " << backward_units << ",\n"
            << "  \"total_error_upper_units\": " << total_units << ",\n"
            << "  \"error_budget_numerator\": 1,\n"
            << "  \"error_budget_denominator\": 20,\n"
            << "  \"positive_pivots\": true,\n"
            << "  \"minimum_diagonal_lower_units\": "
            << lower_units(static_cast<long double>(factor.minimum_diagonal)) << ",\n"
            << "  \"cholesky_theorem\": \"|Delta|<=gamma_(n+1)*|L|*|L|^T;gamma_m=m*u/(1-m*u);u=2^-53\",\n"
            << "  \"full_low_rank_terms\": \"+4*DS*DS/S^2-3*DE*DE/E^2-3*DD*DD/D^2\",\n"
            << "  \"head_hessian_formula\": \"A_head=-4*D2S_head/S+4*DS*DS/S^2-3*DE*DE/E^2-3*DD*DD/D^2+diag(6/D+3/(E|k|^2))\",\n"
            << "  \"velocity_cross_vorticity_sign\": true,\n"
            << "  \"hermitian_signed_modes_counted_once\": true,\n"
            << "  \"input_error_interval_directed\": true,\n"
            << "  \"backward_error_directed\": true,\n"
            << "  \"quarter_shift_exact\": true,\n"
            << "  \"head_coercivity_proved\": true\n"
            << "}\n";
        return 0;
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
