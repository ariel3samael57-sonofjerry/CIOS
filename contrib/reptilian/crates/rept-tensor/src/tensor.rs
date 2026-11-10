//! Tensor values. v0.9 supports rank-2 f32 tensors only.
//!
//! Layout: row-major. Shape is (rows, cols). Data is a Vec<f32>.
//!
//! Operations implemented in v0.9:
//!   - Tensor::zeros<f32, (M, N)>(rows, cols)
//!   - Tensor::add(a, b)       elementwise
//!   - Tensor::matmul(a, b)    (M, K) @ (K, N) -> (M, N)
//!   - Tensor::relu(a)         elementwise max(0, x)

#[derive(Debug, Clone)]
pub struct Tensor {
    pub rows: usize,
    pub cols: usize,
    pub data: Vec<f32>,
}

impl Tensor {
    pub fn zeros(rows: usize, cols: usize) -> Self {
        Self { rows, cols, data: vec![0.0; rows * cols] }
    }

    pub fn add(&self, other: &Tensor) -> Result<Tensor, String> {
        if self.rows != other.rows || self.cols != other.cols {
            return Err(format!(
                "tensor add: shape mismatch ({}x{}) vs ({}x{})",
                self.rows, self.cols, other.rows, other.cols));
        }
        let mut data = Vec::with_capacity(self.data.len());
        for (a, b) in self.data.iter().zip(other.data.iter()) {
            data.push(a + b);
        }
        Ok(Tensor { rows: self.rows, cols: self.cols, data })
    }

    pub fn matmul(&self, other: &Tensor) -> Result<Tensor, String> {
        if self.cols != other.rows {
            return Err(format!(
                "matmul: inner dims differ ({}x{}) @ ({}x{})",
                self.rows, self.cols, other.rows, other.cols));
        }
        let m = self.rows;
        let k = self.cols;
        let n = other.cols;
        let mut data = vec![0.0f32; m * n];
        for i in 0..m {
            for j in 0..n {
                let mut acc = 0.0f32;
                for p in 0..k {
                    acc += self.data[i * k + p] * other.data[p * n + j];
                }
                data[i * n + j] = acc;
            }
        }
        Ok(Tensor { rows: m, cols: n, data })
    }

    pub fn relu(&self) -> Tensor {
        let data = self.data.iter().map(|x| if *x > 0.0 { *x } else { 0.0 }).collect();
        Tensor { rows: self.rows, cols: self.cols, data }
    }
}