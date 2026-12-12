#include "descriptive.hpp"
#include <cmath>
#include <stdexcept>

namespace statistics::descriptive {

    double mean(const std::vector<double>& numbers) {
        if(numbers.empty()) throw std::invalid_argument("Empty dataset");

        double sum = 0;
        for(double x : numbers) sum += x;

        return sum / numbers.size();
    }

    double pVariance(const std::vector<double>& numbers) {
        double avg = mean(numbers);
        double sum = 0;

        for(double x : numbers) sum += std::pow(x - avg, 2);

        return sum / numbers.size();
    }

    double sVariance(const std::vector<double>& numbers) {
        if(numbers.size() < 2) throw std::invalid_argument("Insufficient data");

        double avg = mean(numbers);
        double sum = 0;

        for(double x : numbers) sum += std::pow(x - avg, 2);

        return sum / (numbers.size() - 1);
    }

    double standardDeviation(const std::vector<double>& numbers) {
        return std::sqrt(sVariance(numbers));
    }

    double covariance(const std::vector<double>& x, const std::vector<double>& y) {
        if(x.size() != y.size() || x.size() < 2)
            throw std::invalid_argument("Invalid datasets");

        double mx = mean(x), my = mean(y);
        double sum = 0;

        for(size_t i = 0; i < x.size(); i++)
            sum += (x[i] - mx) * (y[i] - my);

        return sum / (x.size() - 1);
    }

    double correlation(const std::vector<double>& x, const std::vector<double>& y) {
        double sx = sVariance(x), sy = sVariance(y);

        if(sx == 0 || sy == 0) throw std::domain_error("Zero variance");

        return covariance(x, y) / std::sqrt(sx * sy);
    }

    double skewness(const std::vector<double>& numbers) {
        double avg = mean(numbers);
        double sd = std::sqrt(pVariance(numbers));
        if(sd == 0) throw std::domain_error("Zero variance");

        double sum = 0;
        for(double x : numbers) sum += std::pow((x - avg) / sd, 3);

        return sum / numbers.size();
    }

    double kurtosis(const std::vector<double>& numbers) {
        double avg = mean(numbers);
        double sd = std::sqrt(pVariance(numbers));
        if(sd == 0) throw std::domain_error("Zero variance");

        double sum = 0;
        for(double x : numbers) sum += std::pow((x - avg) / sd, 4);

        return sum / numbers.size();
    }

    double rollingMean(const std::vector<double>& numbers, size_t window) {
        if(window == 0 || window > numbers.size())
            throw std::invalid_argument("Invalid window");

        double sum = 0;
        for(size_t i = 0; i < window; i++) sum += numbers[i];

        return sum / window;
    }

    double rollingVolatility(const std::vector<double>& numbers, size_t window) {
        if(window < 2 || window > numbers.size())
            throw std::invalid_argument("Invalid window");

        std::vector<double> data(numbers.end() - window, numbers.end());
        return std::sqrt(sVariance(data));
    }
}