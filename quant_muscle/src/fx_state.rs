use std::sync::atomic::{AtomicI64, Ordering};
use std::sync::Arc;

const FX_SCALE: f64 = 100_000.0; // 5 decimal places of precision

#[derive(Debug, Clone)]
pub struct GlobalFxState {
    pub usd_inr: Arc<AtomicI64>, // Current exchange rate: e.g., 83.50000
}

impl GlobalFxState {
    pub fn new(initial_usd_inr: f64) -> Self {
        Self {
            usd_inr: Arc::new(AtomicI64::new((initial_usd_inr * FX_SCALE) as i64)),
        }
    }

    /// Thread-safe update from a live FOREX data feed
    pub fn update_rate(&self, new_rate: f64) {
        self.usd_inr.store((new_rate * FX_SCALE) as i64, Ordering::Release);
    }

    /// Lock-free conversion for microsecond arbitrage math
    #[inline(always)]
    pub fn inr_to_usd(&self, inr_amount: f64) -> f64 {
        let current_rate = self.usd_inr.load(Ordering::Acquire) as f64 / FX_SCALE;
        inr_amount / current_rate
    }
    
    #[inline(always)]
    pub fn usd_to_inr(&self, usd_amount: f64) -> f64 {
        let current_rate = self.usd_inr.load(Ordering::Acquire) as f64 / FX_SCALE;
        usd_amount * current_rate
    }
}