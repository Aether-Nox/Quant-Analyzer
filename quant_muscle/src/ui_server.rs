use futures_util::{SinkExt, StreamExt};
use std::sync::Arc;
use tokio::net::TcpListener;
use tokio::sync::broadcast;
use tokio_tungstenite::accept_async;
use tokio_tungstenite::tungstenite::protocol::Message;
use serde_json::json;

// Connect to the TradeSignal struct defined in equities_ipc.rs
use crate::equities_ipc::TradeSignal;

/// Spawns a dedicated WebSocket server for the Next.js Dashboard
pub async fn start_dashboard_server(mut rx: broadcast::Receiver<TradeSignal>) {
    // CRITICAL: Bind to 0.0.0.0 in Docker, otherwise the host cannot connect
    let addr = "0.0.0.0:8765";
    let listener = TcpListener::bind(&addr).await.expect("Failed to bind UI WebSocket");
    println!("[UI SERVER] Broadcasting live execution telemetry on ws://{}", addr);

    let (tx_ws, _) = broadcast::channel::<String>(100);
    let tx_ws = Arc::new(tx_ws);

    let tx_ws_clone = Arc::clone(&tx_ws);
    tokio::spawn(async move {
        while let Ok(signal) = rx.recv().await {
            let payload = json!({
                "type": "EXECUTION",
                "symbol_id": signal.symbol_id,
                "action": if signal.action == 1 { "BUY" } else { "SELL" },
                "profit": 0.0, // Calculated dynamically in advanced implementations
                "target_price": signal.target_price
            }).to_string();

            let _ = tx_ws_clone.send(payload);
        }
    });

    while let Ok((stream, _)) = listener.accept().await {
        let mut ws_rx = tx_ws.subscribe();
        
        tokio::spawn(async move {
            if let Ok(ws_stream) = accept_async(stream).await {
                let (mut write, _read) = ws_stream.split();

                while let Ok(msg) = ws_rx.recv().await {
                    if write.send(Message::Text(msg)).await.is_err() {
                        break; // Browser tab was closed
                    }
                }
            }
        });
    }
}   