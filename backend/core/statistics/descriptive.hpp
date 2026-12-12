#pragma once
#include <vector>

namespace statistics::descriptive {
    double mean(const std::vector<double>& numbers);
    double pVariance(const std::vector<double>& numbers);
    double sVariance(const std::vector<double>& numbers);
    double standardDeviation(const std::vector<double>& numbers);

    double covariance(const std::vector<double>& x, const std::vector<double>& y);
    double correlation(const std::vector<double>& x, const std::vector<double>& y);

    double skewness(const std::vector<double>& numbers);
    double kurtosis(const std::vector<double>& numbers);

    double rollingMean(const std::vector<double>& numbers, size_t window);
    double rollingVolatility(const std::vector<double>& numbers, size_t window);
}