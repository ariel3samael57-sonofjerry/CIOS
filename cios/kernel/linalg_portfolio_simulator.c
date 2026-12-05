#include <seal/seal.h>
#include <stdio.h>

using namespace seal;

void simulatePortfolio() {
    // Initialize SEAL context
    EncryptionParameters parms(scheme_type::bfv);
    parms.poly_modulus_degree() = 4096;
    parms.coeff_modulus() = CoeffModulus::BFVDefault(4096);
    parms.plain_modulus() = PlainModulus::Batching(4096, 20);
    SEALContext context(parms);

    // Generate keys
    KeyGenerator keygen(context);
    auto secret_key = keygen.secret_key();
    PublicKey public_key = keygen.public_key();
    RelinKeys relin_keys = keygen.relin_keys();
    GaloisKeys gal_keys = keygen.galois_keys();

    // Create Encryptor, Evaluator, and Decryptor
    Encryptor encryptor(context, public_key);
    Evaluator evaluator(context);
    Decryptor decryptor(context, secret_key);

    // Example matrices
    std::vector<int64_t> data1 = {1, 2, 3, 4};
    std::vector<int64_t> data2 = {5, 6, 7, 8};
    Plaintext pt1(data1.begin(), data1.end());
    Plaintext pt2(data2.begin(), data2.end());

    // Encrypt plaintexts
    Ciphertext ct1 = encryptor.encrypt(pt1);
    Ciphertext ct2 = encryptor.encrypt(pt2);

    // Perform homomorphic addition
    Ciphertext result = evaluator.add(ct1, ct2);

    // Decrypt and print result
    Plaintext decrypted_result;
    decryptor.decrypt(result, decrypted_result);
    std::cout << "Decrypted Result: ";
    for (size_t i = 0; i < decrypted_result.to_string().length(); ++i) {
        if (decrypted_result.to_string()[i] == ',') {
            std::cout << " ";
        } else {
            std::cout << decrypted_result.to_string()[i];
        }
    }
    std::cout << std::endl;
}

int main() {
    simulatePortfolio();
    return 0;
}
