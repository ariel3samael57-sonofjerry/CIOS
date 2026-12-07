#include <seal/seal.h>
#include <stdio.h>

int main() {
    // Initialize SEAL context
    seal::SEALContext context = seal::SEALContext::Create(seal::EncryptionParameters());

    // Create a random number generator
    seal::RandomGeneratorFactory::SetDefaultImplementation("default");
    std::shared_ptr<seal::RandomGenerator> prng = seal::RandomGeneratorFactory::Get();

    // Define some parameters
    int poly_modulus_degree = 4096;
    int coeff_modulus_bits = { 60, 50, 40, 30 };
    seal::CoeffModulus coeff_modulus = seal::CoeffModulus::BFVDefault(poly_modulus_degree);
    seal::EncryptionParameters parms(poly_modulus_degree, coeff_modulus);

    // Initialize the SEAL context again with the defined parameters
    context = seal::SEALContext::Create(parms);

    // Create an encryptor
    seal::Encryptor encryptor(context);

    // Create an evaluator
    seal::Evaluator evaluator(context);

    // Create a decryptor
    seal::Decryptor decryptor(context);

    // Example calculation
    seal::Plaintext plain1("1", context.plain_modulus());
    seal::Ciphertext encrypted1;
    encryptor.encrypt(plain1, encrypted1);

    seal::Plaintext plain2("2", context.plain_modulus());
    seal::Ciphertext encrypted2;
    encryptor.encrypt(plain2, encrypted2);

    seal::Ciphertext result;
    evaluator.add(encrypted1, encrypted2, result);

    seal::Plaintext decrypted_result;
    decryptor.decrypt(result, decrypted_result);

    printf("Decrypted Result: %s\n", decrypted_result.to_string().c_str());

    return 0;
}
