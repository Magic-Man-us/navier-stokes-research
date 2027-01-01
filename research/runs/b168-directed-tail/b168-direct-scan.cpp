#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <string>
#include <vector>

using Integer = __int128_t;
using UnsignedInteger = __uint128_t;

constexpr Integer OUTPUT_SCALE = Integer{1} << 54;

struct Interval {
    Integer lower;
    Integer upper;
};

struct CoefficientRow {
    std::array<int, 3> mode;
    std::array<Interval, 6> coefficient;
};

struct RootRow {
    Interval cosine;
    Interval sine;
};

struct Witness {
    UnsignedInteger squared_upper = 0;
    std::array<int, 3> point{0, 0, 0};
};

Integer parse_integer(const std::string& text) {
    if (text.empty()) {
        throw std::runtime_error("empty integer token");
    }
    bool negative = text.front() == '-';
    std::size_t index = negative ? 1 : 0;
    Integer result = 0;
    for (; index < text.size(); ++index) {
        const char character = text[index];
        if (character < '0' || character > '9') {
            throw std::runtime_error("invalid integer token");
        }
        Integer multiplied;
        if (__builtin_mul_overflow(result, Integer{10}, &multiplied) ||
            __builtin_add_overflow(multiplied, Integer{character - '0'}, &result)) {
            throw std::overflow_error("integer token exceeds signed 128-bit range");
        }
    }
    return negative ? -result : result;
}

std::string decimal(Integer value) {
    if (value == 0) {
        return "0";
    }
    const bool negative = value < 0;
    UnsignedInteger magnitude = negative ? UnsignedInteger(-(value + 1)) + 1 : UnsignedInteger(value);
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

std::string decimal_unsigned(UnsignedInteger value) {
    if (value == 0) {
        return "0";
    }
    std::string result;
    while (value > 0) {
        result.push_back(char('0' + value % 10));
        value /= 10;
    }
    return std::string(result.rbegin(), result.rend());
}

Integer checked_add(Integer left, Integer right) {
    Integer result;
    if (__builtin_add_overflow(left, right, &result)) {
        throw std::overflow_error("signed 128-bit addition overflow");
    }
    return result;
}

Integer checked_subtract(Integer left, Integer right) {
    Integer result;
    if (__builtin_sub_overflow(left, right, &result)) {
        throw std::overflow_error("signed 128-bit subtraction overflow");
    }
    return result;
}

Integer checked_multiply(Integer left, Integer right) {
    Integer result;
    if (__builtin_mul_overflow(left, right, &result)) {
        throw std::overflow_error("signed 128-bit multiplication overflow");
    }
    return result;
}

UnsignedInteger checked_unsigned_add(UnsignedInteger left, UnsignedInteger right) {
    UnsignedInteger result;
    if (__builtin_add_overflow(left, right, &result)) {
        throw std::overflow_error("unsigned 128-bit addition overflow");
    }
    return result;
}

UnsignedInteger checked_unsigned_multiply(UnsignedInteger left, UnsignedInteger right) {
    UnsignedInteger result;
    if (__builtin_mul_overflow(left, right, &result)) {
        throw std::overflow_error("unsigned 128-bit multiplication overflow");
    }
    return result;
}

Integer floor_divide(Integer numerator, Integer denominator) {
    if (denominator <= 0) {
        throw std::runtime_error("fixed-point denominator must be positive");
    }
    const Integer quotient = numerator / denominator;
    const Integer remainder = numerator % denominator;
    return remainder < 0 ? checked_subtract(quotient, 1) : quotient;
}

Integer ceil_divide(Integer numerator, Integer denominator) {
    if (denominator <= 0) {
        throw std::runtime_error("fixed-point denominator must be positive");
    }
    const Integer quotient = numerator / denominator;
    const Integer remainder = numerator % denominator;
    return remainder > 0 ? checked_add(quotient, 1) : quotient;
}

Interval multiply(Interval left, Interval right) {
    const std::array<Integer, 4> products{
        checked_multiply(left.lower, right.lower),
        checked_multiply(left.lower, right.upper),
        checked_multiply(left.upper, right.lower),
        checked_multiply(left.upper, right.upper),
    };
    Integer lower = products.front();
    Integer upper = products.front();
    for (Integer product : products) {
        lower = std::min(lower, product);
        upper = std::max(upper, product);
    }
    return {lower, upper};
}

Interval add(Interval left, Interval right) {
    return {checked_add(left.lower, right.lower), checked_add(left.upper, right.upper)};
}

Interval subtract(Interval left, Interval right) {
    return {checked_subtract(left.lower, right.upper), checked_subtract(left.upper, right.lower)};
}

Interval divide_outward(Interval value, Integer denominator) {
    return {floor_divide(value.lower, denominator), ceil_divide(value.upper, denominator)};
}

Interval scale(Interval value, int factor) {
    if (factor >= 0) {
        return {checked_multiply(value.lower, factor), checked_multiply(value.upper, factor)};
    }
    return {checked_multiply(value.upper, factor), checked_multiply(value.lower, factor)};
}

Interval imaginary_product(
    Interval coefficient_real,
    Interval coefficient_imaginary,
    const RootRow& phase,
    Integer root_scale
) {
    return divide_outward(
        add(
            multiply(coefficient_real, phase.sine),
            multiply(coefficient_imaginary, phase.cosine)
        ),
        root_scale
    );
}

Integer absolute_upper(Interval value) {
    const Integer lower_absolute =
        value.lower < 0 ? checked_subtract(0, value.lower) : value.lower;
    const Integer upper_absolute =
        value.upper < 0 ? checked_subtract(0, value.upper) : value.upper;
    return std::max(lower_absolute, upper_absolute);
}

std::vector<CoefficientRow> read_coefficients(const std::string& path, Integer& scale_value) {
    std::ifstream input(path);
    if (!input) {
        throw std::runtime_error("cannot open coefficient table");
    }
    std::string scale_token;
    std::size_t count;
    input >> scale_token >> count;
    scale_value = parse_integer(scale_token);
    std::vector<CoefficientRow> rows(count);
    for (CoefficientRow& row : rows) {
        input >> row.mode[0] >> row.mode[1] >> row.mode[2];
        for (Interval& component : row.coefficient) {
            std::string lower;
            std::string upper;
            input >> lower >> upper;
            component = {parse_integer(lower), parse_integer(upper)};
            if (component.lower > component.upper) {
                throw std::runtime_error("coefficient interval is reversed");
            }
        }
    }
    std::string trailing;
    if (!input || input >> trailing) {
        throw std::runtime_error("coefficient table census or trailing-data failure");
    }
    return rows;
}

std::array<RootRow, 24> read_roots(const std::string& path, Integer& scale_value) {
    std::ifstream input(path);
    if (!input) {
        throw std::runtime_error("cannot open root table");
    }
    std::string scale_token;
    std::size_t count;
    input >> scale_token >> count;
    scale_value = parse_integer(scale_token);
    if (count != 24) {
        throw std::runtime_error("the root table must have order 24");
    }
    std::array<RootRow, 24> roots;
    for (RootRow& root : roots) {
        std::string cosine_lower;
        std::string cosine_upper;
        std::string sine_lower;
        std::string sine_upper;
        input >> cosine_lower >> cosine_upper >> sine_lower >> sine_upper;
        root = {
            {parse_integer(cosine_lower), parse_integer(cosine_upper)},
            {parse_integer(sine_lower), parse_integer(sine_upper)},
        };
        if (root.cosine.lower > root.cosine.upper || root.sine.lower > root.sine.upper) {
            throw std::runtime_error("root interval is reversed");
        }
    }
    std::string trailing;
    if (!input || input >> trailing) {
        throw std::runtime_error("root table census or trailing-data failure");
    }
    return roots;
}

int positive_modulo(int value, int modulus) {
    const int residue = value % modulus;
    return residue < 0 ? residue + modulus : residue;
}

int main(int argument_count, char** arguments) {
    try {
        if (argument_count != 3) {
            throw std::runtime_error("usage: b168-direct-scan COEFFICIENTS ROOTS");
        }
        Integer coefficient_scale;
        Integer root_scale;
        const std::vector<CoefficientRow> rows = read_coefficients(arguments[1], coefficient_scale);
        const std::array<RootRow, 24> roots = read_roots(arguments[2], root_scale);
        if (rows.size() != 3561) {
            throw std::runtime_error("the rho12 representative census drifted");
        }
        if (coefficient_scale % OUTPUT_SCALE != 0) {
            throw std::runtime_error("the output scale must divide the coefficient scale");
        }
        const Integer output_divisor = coefficient_scale / OUTPUT_SCALE;

        Witness gradient_witness;
        Witness omega_witness;
        for (int first = 0; first < 24; ++first) {
            for (int second = 0; second < 24; ++second) {
                for (int third = 0; third < 24; ++third) {
                    std::array<std::array<Interval, 3>, 3> gradient{};
                    for (const CoefficientRow& row : rows) {
                        const int phase_index = positive_modulo(
                            row.mode[0] * first + row.mode[1] * second + row.mode[2] * third,
                            24
                        );
                        const RootRow& phase = roots[phase_index];
                        for (int component = 0; component < 3; ++component) {
                            const Interval imaginary = imaginary_product(
                                row.coefficient[2 * component],
                                row.coefficient[2 * component + 1],
                                phase,
                                root_scale
                            );
                            for (int derivative = 0; derivative < 3; ++derivative) {
                                gradient[component][derivative] = add(
                                    gradient[component][derivative],
                                    scale(imaginary, -2 * row.mode[derivative])
                                );
                            }
                        }
                    }
                    UnsignedInteger gradient_squared = 0;
                    for (const auto& component : gradient) {
                        for (Interval entry : component) {
                            const Integer magnitude = absolute_upper(
                                divide_outward(entry, output_divisor)
                            );
                            const UnsignedInteger square = checked_unsigned_multiply(
                                UnsignedInteger(magnitude), UnsignedInteger(magnitude)
                            );
                            gradient_squared = checked_unsigned_add(gradient_squared, square);
                        }
                    }
                    const std::array<Interval, 3> omega{
                        subtract(gradient[2][1], gradient[1][2]),
                        subtract(gradient[0][2], gradient[2][0]),
                        subtract(gradient[1][0], gradient[0][1]),
                    };
                    UnsignedInteger omega_squared = 0;
                    for (Interval entry : omega) {
                        const Integer magnitude = absolute_upper(
                            divide_outward(entry, output_divisor)
                        );
                        const UnsignedInteger square = checked_unsigned_multiply(
                            UnsignedInteger(magnitude), UnsignedInteger(magnitude)
                        );
                        omega_squared = checked_unsigned_add(omega_squared, square);
                    }
                    if (gradient_squared > gradient_witness.squared_upper) {
                        gradient_witness = {gradient_squared, {first, second, third}};
                    }
                    if (omega_squared > omega_witness.squared_upper) {
                        omega_witness = {omega_squared, {first, second, third}};
                    }
                }
            }
        }

        const UnsignedInteger squared_denominator = checked_unsigned_multiply(
            UnsignedInteger(OUTPUT_SCALE), UnsignedInteger(OUTPUT_SCALE)
        );
        const bool gradient_gate =
            checked_unsigned_multiply(gradient_witness.squared_upper, 250 * 250) <=
            checked_unsigned_multiply(squared_denominator, 39 * 39);
        const bool omega_gate =
            checked_unsigned_multiply(omega_witness.squared_upper, 1000 * 1000) <=
            checked_unsigned_multiply(squared_denominator, 189 * 189);
        std::cout
            << "{\n"
            << "  \"schema_version\": \"b168-directed-grid-scan-v1\",\n"
            << "  \"method\": \"direct_24_cubed_checked_integer_interval_accumulation\",\n"
            << "  \"grid_size\": 24,\n"
            << "  \"grid_points\": 13824,\n"
            << "  \"representatives\": " << rows.size() << ",\n"
            << "  \"coefficient_scale\": " << decimal(coefficient_scale) << ",\n"
            << "  \"root_scale\": " << decimal(root_scale) << ",\n"
            << "  \"norm_output_scale\": " << decimal(OUTPUT_SCALE) << ",\n"
            << "  \"gradient_squared_upper_numerator\": "
            << decimal_unsigned(gradient_witness.squared_upper) << ",\n"
            << "  \"gradient_squared_upper_denominator\": "
            << decimal_unsigned(squared_denominator) << ",\n"
            << "  \"gradient_witness\": [" << gradient_witness.point[0] << ", "
            << gradient_witness.point[1] << ", " << gradient_witness.point[2] << "],\n"
            << "  \"gradient_gate_39_over_250\": "
            << (gradient_gate ? "true" : "false") << ",\n"
            << "  \"omega_squared_upper_numerator\": "
            << decimal_unsigned(omega_witness.squared_upper) << ",\n"
            << "  \"omega_squared_upper_denominator\": "
            << decimal_unsigned(squared_denominator) << ",\n"
            << "  \"omega_witness\": [" << omega_witness.point[0] << ", "
            << omega_witness.point[1] << ", " << omega_witness.point[2] << "],\n"
            << "  \"omega_gate_189_over_1000\": " << (omega_gate ? "true" : "false")
            << ",\n"
            << "  \"interval_product_count\": " << (13824ULL * rows.size() * 6ULL) << "\n"
            << "}\n";
        return gradient_gate && omega_gate ? 0 : 2;
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
