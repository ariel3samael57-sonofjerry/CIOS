// Copyright (c) 2023 Your Name

use std::time::{Duration, Instant};

/// Represents the fitness parameters for paper trading in the CIOS model.
pub struct PaperMultiObjectiveFitness {
    /// Maximum drawdown duration allowed during backtesting.
    pub max_drawdown_duration: Duration,
}

impl PaperMultiObjectiveFitness {
    /// Creates a new instance of PaperMultiObjectiveFitness with default values.
    pub fn new() -> Self {
        PaperMultiObjectiveFitness {
            max_drawdown_duration: Duration::from_secs(86400), // Default to 24 hours
        }
    }

    /// Checks if the given drawdown duration exceeds the maximum allowed duration.
    pub fn check_max_drawdown(&self, drawdown_duration: Duration) -> bool {
        drawdown_duration > self.max_drawdown_duration
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_check_max_drawdown() {
        let fitness = PaperMultiObjectiveFitness::new();
        assert!(fitness.check_max_drawdown(Duration::from_secs(90000))); // 25 hours should exceed the default limit
        assert!(!fitness.check_max_drawdown(Duration::from_secs(86400))); // 24 hours should not exceed the default limit
    }
}
