// Copyright (c) 2023 Your Name

// Permission is hereby granted, free of charge, to any person obtaining a copy
// of this software and associated documentation files (the "Software"), to deal
// in the Software without restriction, including without limitation the rights
// to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
// copies of the Software, and to permit persons to whom the Software is
// furnished to do so, subject to the following conditions:

// The above copyright notice and this permission notice shall be included in all
// copies or substantial portions of the Software.

// THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
// IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
// FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
// AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
// LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
// OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
// SOFTWARE.

use rand::Rng;
use std::time::{SystemTime, UNIX_EPOCH};

pub fn monte_carlo_simulation(initial_price: f64, volatility: f64, time_steps: u32, simulations: u32) -> Vec<f64> {
    let mut rng = rand::thread_rng();
    let mut results = Vec::with_capacity(simulations as usize);

    for _ in 0..simulations {
        let mut current_price = initial_price;
        for _ in 0..time_steps {
            let random_number = rng.gen::<f64>();
            current_price *= (1.0 + volatility * ((random_number - 0.5) * 2.0).sqrt());
        }
        results.push(current_price);
    }

    results
}

fn main() {
    let initial_price = 100.0;
    let volatility = 0.1;
    let time_steps = 252;
    let simulations = 1000;

    let prices = monte_carlo_simulation(initial_price, volatility, time_steps, simulations);
    println!("Simulated Prices: {:?}", prices);
}
