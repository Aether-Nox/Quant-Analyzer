use std::sync::atomic::{AtomicI64, AtomicU64, Ordering};
use std::time::{SystemTime, UNIX_EPOCH};

// Scale prices by 10^8 for integer math to avoid Floating Point precision loss
pub const PRICE_SCALE: i64 = 100_000_000;

#[derive(Debug)]
pub struct GlobalAssetNode {
    pub provider_id: u8,        // e.g., 1 for Dhan(NSE), 2 for Alpaca(NYSE), 3 for Binance
    pub asset_price: AtomicI64, // The live spot price scaled to integer
    pub updated_at: AtomicU64,  // Timestamp of the last tick
    pub ping_ms: u32,           // Static network latency to this specific datacenter
}

impl GlobalAssetNode {
    pub fn new(provider_id: u8, ping_ms: u32) -> Self {
        Self {
            provider_id,
            asset_price: AtomicI64::new(0),
            updated_at: AtomicU64::new(0),
            ping_ms,
        }
    }

    // O(1) Lock-Free update from the ingestion WebSocket
    pub fn update_tick(&self, new_price: f64) {
        let timestamp = SystemTime::now().duration_since(UNIX_EPOCH).unwrap().as_millis() as u64;
        self.asset_price.store((new_price * PRICE_SCALE as f64) as i64, Ordering::Release);
        self.updated_at.store(timestamp, Ordering::Release);
    }

    // Calculates the "Realizable" Price by factoring in your network delay to the exchange
    pub fn get_latency_adjusted_price(&self, slippage_bps_per_ms: f64) -> f64 {
        let raw_price = self.asset_price.load(Ordering::Acquire) as f64 / PRICE_SCALE as f64;
        
        // Slippage penalty: The longer it takes your order to arrive, the worse price you get
        let latency_penalty = raw_price * (self.ping_ms as f64 * slippage_bps_per_ms / 10000.0);
        
        raw_price + latency_penalty // Returns the penalized true cost
    }
}