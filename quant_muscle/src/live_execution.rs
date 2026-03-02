use reqwest::{Client, header};
use serde_json::json;
use std::env;
use hmac::{Hmac, Mac};
use sha2::Sha256;
use std::time::{SystemTime, UNIX_EPOCH};

pub struct BrokerAPI {
    client: Client,
    api_key: String,
    api_secret: String,
    client_id: String,
}

impl BrokerAPI {
    pub fn new() -> Self {
        let mut headers = header::HeaderMap::new();
        headers.insert("Content-Type", header::HeaderValue::from_static("application/json"));
        
        Self {
            client: Client::builder().default_headers(headers).build().unwrap(),
            api_key: env::var("BROKER_API_KEY").unwrap_or_default(),
            api_secret: env::var("BROKER_API_SECRET").unwrap_or_default(),
            client_id: env::var("BROKER_CLIENT_ID").unwrap_or_default(),
        }
    }

    pub async fn execute_live_trade(&self, symbol: &str, quantity: i32, is_buy: bool) {
        let transaction_type = if is_buy { "BUY" } else { "SELL" };
        let timestamp = SystemTime::now().duration_since(UNIX_EPOCH).unwrap().as_millis();
        
        // Block execution if keys are missing to prevent API crashes
        if self.api_secret.is_empty() {
            println!("[LIVE EXECUTION REJECTED] Broker API keys missing. Cannot trade {} shares of {}", quantity, symbol);
            return;
        }

        let payload = json!({
            "dhanClientId": self.client_id,
            "correlationId": format!("algo_{}", timestamp),
            "transactionType": transaction_type,
            "exchangeSegment": "NSE_EQ",
            "productType": "INTRADAY",
            "orderType": "MARKET",
            "validity": "DAY",
            "securityId": symbol,
            "quantity": quantity
        }).to_string();

        let mut mac = Hmac::<Sha256>::new_from_slice(self.api_secret.as_bytes()).unwrap();
        mac.update(payload.as_bytes());
        let signature = hex::encode(mac.finalize().into_bytes());

        let response = self.client.post("https://api.dhan.co/orders")
            .header("access-token", &signature)
            .header("client-id", &self.api_key)
            .body(payload)
            .send()
            .await;

        match response {
            Ok(res) if res.status().is_success() => println!("[LIVE] Executed {} on {}", transaction_type, symbol),
            Ok(res) => println!("[FAILED] Broker rejected the order. Status: {}", res.status()),
            Err(e) => println!("[NETWORK ERROR] {}", e),
        }
    }
}