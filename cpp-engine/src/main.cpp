
#include <iostream>
#include <vector>
#include <numeric>
#include <iomanip>

double calculateAverage(const std::vector<double>& prices) {
    if (prices.empty()) {
        return 0.0;
    }

    double sum = std::accumulate(
        prices.begin(),
        prices.end(),
        0.0
    );

    return sum / prices.size();
}

int main() {
    std::vector<double> prices = {
        100.00, 101.50, 102.00, 100.75,
        103.00, 104.50, 103.75, 106.00
    };

    double average = calculateAverage(prices);

    std::cout << std::fixed << std::setprecision(2);
    std::cout << "=== C++ Trading Engine ===\n";
    std::cout << "Number of prices: " << prices.size() << '\n';
    std::cout << "Average price: $" << average << '\n';

    return 0;
}
