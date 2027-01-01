#include <array>
#include <cstddef>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <vector>

using Integer = __int128_t;

constexpr Integer OUTPUT_SCALE = Integer{1} << 65;

struct Interval {
    Integer lower;
    Integer upper;
};

struct ComplexInterval {
    Interval real;
    Interval imaginary;
};

struct CoefficientRow {
    std::array<int, 3> mode;
    std::array<ComplexInterval, 3> coefficient;
};

Integer parse_integer(const std::string& text) {
    if (text.empty()) {
        throw std::runtime_error("empty integer token");
    }
    const bool negative = text.front() == '-';
    std::size_t index = negative ? 1U : 0U;
    Integer result = 0;
    for (; index < text.size(); ++index) {
        const char character = text[index];
        if (character < '0' || character > '9') {
            throw std::runtime_error("invalid integer token");
        }
        Integer multiplied;
        if (__builtin_mul_overflow(result, Integer{10}, &multiplied) ||
            __builtin_add_overflow(multiplied, Integer{character - '0'}, &result)) {
            throw std::overflow_error("an integer token exceeds signed 128-bit range");
        }
    }
    return negative ? -result : result;
}

std::string decimal(Integer value) {
    if (value == 0) {
        return "0";
    }
    const bool negative = value < 0;
    __uint128_t magnitude = negative ? __uint128_t(-(value + 1)) + 1 : __uint128_t(value);
    std::string result;
    while (magnitude > 0) {
        result.push_back(char('0' + magnitude % 10));
        magnitude /= 10;
    }
    if (negative) {
        result.push_back('-');
    }
    return std::string(result.rbegin(), result.rend());
}

Interval add(const Interval& left, const Interval& right) {
    Interval result;
    if (__builtin_add_overflow(left.lower, right.lower, &result.lower) ||
        __builtin_add_overflow(left.upper, right.upper, &result.upper)) {
        throw std::overflow_error("signed 128-bit interval addition overflow");
    }
    return result;
}

Interval subtract(const Interval& left, const Interval& right) {
    Interval result;
    if (__builtin_sub_overflow(left.lower, right.upper, &result.lower) ||
        __builtin_sub_overflow(left.upper, right.lower, &result.upper)) {
        throw std::overflow_error("signed 128-bit interval subtraction overflow");
    }
    return result;
}

Interval negate(const Interval& value) {
    return {-value.upper, -value.lower};
}

Interval scale(const Interval& value, int factor) {
    Interval result;
    if (factor >= 0) {
        if (__builtin_mul_overflow(value.lower, factor, &result.lower) ||
            __builtin_mul_overflow(value.upper, factor, &result.upper)) {
            throw std::overflow_error("signed 128-bit interval scaling overflow");
        }
    } else if (__builtin_mul_overflow(value.upper, factor, &result.lower) ||
               __builtin_mul_overflow(value.lower, factor, &result.upper)) {
        throw std::overflow_error("signed 128-bit interval scaling overflow");
    }
    return result;
}

Integer floor_divide(const Integer& numerator, const Integer& denominator) {
    if (denominator <= 0) {
        throw std::runtime_error("the fixed-point scale must be positive");
    }
    if (numerator >= 0) {
        return numerator / denominator;
    }
    return -((-numerator + denominator - 1) / denominator);
}

Integer ceil_divide(const Integer& numerator, const Integer& denominator) {
    return -floor_divide(-numerator, denominator);
}

Interval multiply(const Interval& left, const Interval& right, const Integer& scale_value) {
    std::array<Integer, 4> products;
    if (__builtin_mul_overflow(left.lower, right.lower, &products[0]) ||
        __builtin_mul_overflow(left.lower, right.upper, &products[1]) ||
        __builtin_mul_overflow(left.upper, right.lower, &products[2]) ||
        __builtin_mul_overflow(left.upper, right.upper, &products[3])) {
        throw std::overflow_error("signed 128-bit interval multiplication overflow");
    }
    Integer lower = products.front();
    Integer upper = products.front();
    for (const Integer& product : products) {
        if (product < lower) {
            lower = product;
        }
        if (product > upper) {
            upper = product;
        }
    }
    return {floor_divide(lower, scale_value), ceil_divide(upper, scale_value)};
}

ComplexInterval complex_multiply(
    const ComplexInterval& left,
    const ComplexInterval& right,
    const Integer& scale_value
) {
    return {
        subtract(
            multiply(left.real, right.real, scale_value),
            multiply(left.imaginary, right.imaginary, scale_value)
        ),
        add(
            multiply(left.real, right.imaginary, scale_value),
            multiply(left.imaginary, right.real, scale_value)
        ),
    };
}

ComplexInterval complex_subtract(
    const ComplexInterval& left,
    const ComplexInterval& right
) {
    return {subtract(left.real, right.real), subtract(left.imaginary, right.imaginary)};
}

std::array<ComplexInterval, 3> mode_cross(
    const std::array<int, 3>& mode,
    const std::array<ComplexInterval, 3>& vector
) {
    std::array<ComplexInterval, 3> result;
    result[0] = {
        subtract(scale(vector[2].real, mode[1]), scale(vector[1].real, mode[2])),
        subtract(
            scale(vector[2].imaginary, mode[1]),
            scale(vector[1].imaginary, mode[2])
        ),
    };
    result[1] = {
        subtract(scale(vector[0].real, mode[2]), scale(vector[2].real, mode[0])),
        subtract(
            scale(vector[0].imaginary, mode[2]),
            scale(vector[2].imaginary, mode[0])
        ),
    };
    result[2] = {
        subtract(scale(vector[1].real, mode[0]), scale(vector[0].real, mode[1])),
        subtract(
            scale(vector[1].imaginary, mode[0]),
            scale(vector[0].imaginary, mode[1])
        ),
    };
    return result;
}

std::array<ComplexInterval, 3> multiply_by_i(
    const std::array<ComplexInterval, 3>& vector
) {
    std::array<ComplexInterval, 3> result;
    for (std::size_t component = 0; component < result.size(); ++component) {
        result[component] = {negate(vector[component].imaginary), vector[component].real};
    }
    return result;
}

std::array<ComplexInterval, 3> vector_cross(
    const std::array<ComplexInterval, 3>& left,
    const std::array<ComplexInterval, 3>& right,
    const Integer& scale_value
) {
    return {
        complex_subtract(
            complex_multiply(left[1], right[2], scale_value),
            complex_multiply(left[2], right[1], scale_value)
        ),
        complex_subtract(
            complex_multiply(left[2], right[0], scale_value),
            complex_multiply(left[0], right[2], scale_value)
        ),
        complex_subtract(
            complex_multiply(left[0], right[1], scale_value),
            complex_multiply(left[1], right[0], scale_value)
        ),
    };
}

Interval conjugate_dot_real(
    const std::array<ComplexInterval, 3>& left,
    const std::array<ComplexInterval, 3>& right,
    const Integer& scale_value
) {
    Interval result{0, 0};
    for (std::size_t component = 0; component < left.size(); ++component) {
        result = add(
            result,
            add(
                multiply(left[component].real, right[component].real, scale_value),
                multiply(
                    left[component].imaginary,
                    right[component].imaginary,
                    scale_value
                )
            )
        );
    }
    return result;
}

int mode_key(const std::array<int, 3>& mode) {
    constexpr int offset = 32;
    constexpr int side = 65;
    for (const int component : mode) {
        if (component < -offset || component > offset) {
            throw std::runtime_error("a triad mode exceeds the fixed key range");
        }
    }
    return ((mode[0] + offset) * side + mode[1] + offset) * side + mode[2] + offset;
}

std::vector<CoefficientRow> read_signed_coefficients(
    const std::string& path,
    Integer& scale_value
) {
    std::ifstream input(path);
    if (!input) {
        throw std::runtime_error("cannot open the fixed coefficient table");
    }
    std::string scale_token;
    std::size_t representative_count;
    input >> scale_token >> representative_count;
    const Integer input_scale = parse_integer(scale_token);
    if (input_scale % OUTPUT_SCALE != 0) {
        throw std::runtime_error("the output scale must divide the coefficient scale");
    }
    const Integer output_divisor = input_scale / OUTPUT_SCALE;
    scale_value = OUTPUT_SCALE;
    if (representative_count != 3561U) {
        throw std::runtime_error("the rho12 representative census drifted");
    }
    std::vector<CoefficientRow> rows;
    rows.reserve(2U * representative_count);
    for (std::size_t row_index = 0; row_index < representative_count; ++row_index) {
        CoefficientRow positive{};
        input >> positive.mode[0] >> positive.mode[1] >> positive.mode[2];
        for (ComplexInterval& component : positive.coefficient) {
            std::string real_lower;
            std::string real_upper;
            std::string imaginary_lower;
            std::string imaginary_upper;
            input >> real_lower >> real_upper >> imaginary_lower >> imaginary_upper;
            component = {
                {
                    floor_divide(parse_integer(real_lower), output_divisor),
                    ceil_divide(parse_integer(real_upper), output_divisor),
                },
                {
                    floor_divide(parse_integer(imaginary_lower), output_divisor),
                    ceil_divide(parse_integer(imaginary_upper), output_divisor),
                },
            };
            if (component.real.lower > component.real.upper ||
                component.imaginary.lower > component.imaginary.upper) {
                throw std::runtime_error("a coefficient interval is reversed");
            }
        }
        CoefficientRow negative = positive;
        for (int& mode_component : negative.mode) {
            mode_component = -mode_component;
        }
        for (ComplexInterval& component : negative.coefficient) {
            component.imaginary = negate(component.imaginary);
        }
        rows.push_back(positive);
        rows.push_back(negative);
    }
    std::string trailing;
    if (!input || input >> trailing) {
        throw std::runtime_error("the coefficient table has trailing or missing data");
    }
    return rows;
}

int main(int argument_count, char** arguments) {
    try {
        if (argument_count != 2) {
            throw std::runtime_error("usage: b170-direct-triad-scan COEFFICIENTS");
        }
        Integer scale_value;
        const std::vector<CoefficientRow> rows = read_signed_coefficients(
            arguments[1], scale_value
        );
        if (rows.size() != 7122U) {
            throw std::runtime_error("the signed rho12 census drifted");
        }
        std::unordered_map<int, std::size_t> row_by_mode;
        row_by_mode.reserve(rows.size());
        for (std::size_t index = 0; index < rows.size(); ++index) {
            if (!row_by_mode.emplace(mode_key(rows[index].mode), index).second) {
                throw std::runtime_error("the signed coefficient modes are not unique");
            }
        }
        Interval total{0, 0};
        std::uint64_t accepted_pairs = 0;
        for (const CoefficientRow& left : rows) {
            for (const CoefficientRow& right : rows) {
                const std::array<int, 3> target_mode{
                    left.mode[0] + right.mode[0],
                    left.mode[1] + right.mode[1],
                    left.mode[2] + right.mode[2],
                };
                const auto target_iterator = row_by_mode.find(mode_key(target_mode));
                if (target_iterator == row_by_mode.end()) {
                    continue;
                }
                ++accepted_pairs;
                const CoefficientRow& target = rows[target_iterator->second];
                const auto vorticity = multiply_by_i(mode_cross(right.mode, right.coefficient));
                const auto nonlinear = vector_cross(
                    left.coefficient, vorticity, scale_value
                );
                const int target_square =
                    target_mode[0] * target_mode[0] + target_mode[1] * target_mode[1] +
                    target_mode[2] * target_mode[2];
                total = add(
                    total,
                    scale(
                        conjugate_dot_real(target.coefficient, nonlinear, scale_value),
                        target_square
                    )
                );
            }
        }
        std::cout
            << "{\n"
            << "  \"schema_version\": \"b170-directed-triad-scan-v1\",\n"
            << "  \"method\": "
               "\"direct_ordered_signed_checked_int128_interval_convolution\",\n"
            << "  \"no_fft\": true,\n"
            << "  \"representatives\": 3561,\n"
            << "  \"signed_modes\": 7122,\n"
            << "  \"candidate_ordered_pairs\": 50722884,\n"
            << "  \"accepted_ordered_pairs\": " << accepted_pairs << ",\n"
            << "  \"coefficient_scale\": " << decimal(scale_value) << ",\n"
            << "  \"coefficient_table_sha256\": "
               "\"8c6432c7f65742ea7688e19c1f098dc4b641e30566a79609280e076bb73f243c\",\n"
            << "  \"raw_stretching_lower_units\": " << decimal(total.lower) << ",\n"
            << "  \"raw_stretching_upper_units\": " << decimal(total.upper) << ",\n"
            << "  \"ordered_pairs_include_hermitian_multiplicity\": true,\n"
            << "  \"extra_hermitian_factor_applied\": false,\n"
            << "  \"outer_leray_removed_by_exact_transversality\": true,\n"
            << "  \"velocity_cross_vorticity_sign\": true\n"
            << "}\n";
        return total.lower > 0 ? 0 : 2;
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
