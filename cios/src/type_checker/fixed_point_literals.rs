// Copyright (c) 2023 Your Name <your.email@example.com>
//
// Permission to use, copy, modify, and distribute this software for any
// purpose with or without fee is hereby granted, provided that the above
// copyright notice and this permission notice appear in all copies.
//
// THE SOFTWARE IS PROVIDED "AS IS" AND THE AUTHOR DISCLAIMS ALL WARRANTIES
// WITH REGARD TO THIS SOFTWARE INCLUDING ALL IMPLIED WARRANTIES OF
// MERCHANTABILITY AND FITNESS. IN NO EVENT SHALL THE AUTHOR BE LIABLE FOR
// ANY SPECIAL, DIRECT, INDIRECT, OR CONSEQUENTIAL DAMAGES OR ANY DAMAGES
// WHATSOEVER RESULTING FROM LOSS OF USE, DATA OR PROFITS, WHETHER IN AN
// ACTION OF CONTRACT, NEGLIGENCE OR OTHER TORTIOUS ACTION, ARISING OUT OF
// OR IN CONNECTION WITH THE USE OR PERFORMANCE OF THIS SOFTWARE.

pub mod fixed_point_literals {
    pub fn parse_fixed_point(s: &str) -> Result<f64, &'static str> {
        if s.contains('.') {
            let parts: Vec<&str> = s.split('.').collect();
            if parts.len() != 2 {
                return Err("Invalid fixed-point format");
            }
            let int_part = parts[0].parse::<f64>().map_err(|_| "Failed to parse integer part")?;
            let frac_part = parts[1].parse::<f64>().map_err(|_| "Failed to parse fractional part")?;
            Ok(int_part + frac_part / 100.0)
        } else {
            s.parse().map_err(|_| "Invalid fixed-point format")
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_parse_fixed_point() {
        assert_eq!(parse_fixed_point("123.45").unwrap(), 123.45);
        assert_eq!(parse_fixed_point("0.99").unwrap(), 0.99);
        assert_eq!(parse_fixed_point("100").unwrap(), 100.0);
        assert!(parse_fixed_point("123.").is_err());
        assert!(parse_fixed_point(".45").is_err());
        assert!(parse_fixed_point("abc").is_err());
    }
}
