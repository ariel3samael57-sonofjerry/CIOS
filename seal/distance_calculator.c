#include <seal/seal.h>
#include <math.h>

// Define a DistanceCalculator class to handle distance calculations
class DistanceCalculator {
public:
    // Calculate Euclidean distance between two points in n-dimensional space
    static double calculateEuclideanDistance(const std::vector<double>& point1, const std::vector<double>& point2) {
        if (point1.size() != point2.size()) {
            throw std::invalid_argument("Points must have the same number of dimensions");
        }
        double sum = 0.0;
        for (size_t i = 0; i < point1.size(); ++i) {
            sum += pow(point1[i] - point2[i], 2);
        }
        return sqrt(sum);
    }
};

// Example usage
int main() {
    std::vector<double> pointA = {1.0, 2.0, 3.0};
    std::vector<double> pointB = {4.0, 5.0, 6.0};
    try {
        double distance = DistanceCalculator::calculateEuclideanDistance(pointA, pointB);
        std::cout << "Distance: " << distance << std::endl;
    } catch (const std::exception& e) {
        std::cerr << "Error: " << e.what() << std::endl;
    }
    return 0;
}
