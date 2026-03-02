use chrono::{Datelike, Timelike, Utc, Weekday};

#[derive(Debug, PartialEq)]
pub enum Exchange {
    NSE,     // National Stock Exchange (India)
    NYSE,    // New York Stock Exchange (USA)
    LSE,     // London Stock Exchange (UK)
    BINANCE, // Global Crypto (24/7)
}

pub struct MarketClock;

impl MarketClock {
    /// Determines if a specific global exchange is currently accepting live orders.
    /// All calculations are done in strictly UTC to avoid server local-time bugs.
    pub fn is_market_open(exchange: &Exchange) -> bool {
        let now = Utc::now();
        let hour = now.hour();
        let minute = now.minute();
        let current_time_decimal = hour as f32 + (minute as f32 / 60.0);

        // Weekends are closed for all equities
        if now.weekday() == Weekday::Sat || now.weekday() == Weekday::Sun {
            if *exchange != Exchange::BINANCE {
                return false;
            }
        }

        match exchange {
            // NSE: 03:45 to 10:00 UTC (9:15 AM to 3:30 PM IST)
            Exchange::NSE => current_time_decimal >= 3.75 && current_time_decimal < 10.0,
            
            // NYSE: 14:30 to 21:00 UTC (9:30 AM to 4:00 PM EST)
            Exchange::NYSE => current_time_decimal >= 14.5 && current_time_decimal < 21.0,
            
            // LSE: 08:00 to 16:30 UTC (8:00 AM to 4:30 PM GMT)
            Exchange::LSE => current_time_decimal >= 8.0 && current_time_decimal < 16.5,
            
            // Crypto never sleeps
            Exchange::BINANCE => true, 
        }
    }
}