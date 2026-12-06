#ifndef SEAL_STDLIB_LINEAR_ALGEBRA_H
#define SEAL_STDLIB_LINEAR_ALGEBRA_H

#include <seal/seal.h>

namespace seal {
    namespace linalg {

        // Adds two vectors element-wise.
        void add_vectors(const std::vector<seal::Plaintext>& vec1, const std::vector<seal::Plaintext>& vec2, std::vector<seal::Plaintext>& result);

        // Multiplies a vector by a scalar.
        void multiply_vector_by_scalar(const std::vector<seal::Plaintext>& vec, const seal::Plaintext& scalar, std::vector<seal::Plaintext>& result);

        // Computes the dot product of two vectors.
        seal::Plaintext dot_product(const std::vector<seal::Plaintext>& vec1, const std::vector<seal::Plaintext>& vec2);

        // Checks if two vectors are equal.
        bool vectors_equal(const std::vector<seal::Plaintext>& vec1, const std::vector<seal::Plaintext>& vec2);

    } // namespace linalg
} // namespace seal

#endif // SEAL_STDLIB_LINEAR_ALGEBRA_H
