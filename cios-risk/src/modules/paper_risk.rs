// Copyright 2023 Your Name <your.email@example.com>
//
// Licensed under the Apache License, Version 2.0 (the "License");
// you may not use this file except in compliance with the License.
// You may obtain a copy of the License at
//
//     http://www.apache.org/licenses/LICENSE-2.0
//
// Unless required by applicable law or agreed to in writing, software
// distributed under the License is distributed on an "AS IS" BASIS,
// WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
// See the License for the specific language governing permissions and
// limitations under the License.

use std::time::{Duration, Instant};

pub struct MaximumDrawdownCircuitBreaker {
    max_drawdown_percentage: f64,
    last_price: Option<f64>,
    last_update_time: Option<Instant>,
}

impl MaximumDrawdownCircuitBreaker {
    pub fn new(max_drawdown_percentage: f64) -> Self {
        MaximumDrawdownCircuitBreaker {
            max_drawdown_percentage,
            last_price: None,
            last_update_time: None,
        }
    }

    pub fn update(&mut self, current_price: f64) {
        if let Some(last_price) = self.last_price {
            let drawdown = ((last_price - current_price) / last_price) * 100.0;
            if drawdown > self.max_drawdown_percentage {
                // Implement logic to handle maximum drawdown breach
                println!("Maximum drawdown breached: {}%", drawdown);
            }
        }
        self.last_price = Some(current_price);
        self.last_update_time = Some(Instant::now());
    }
}
