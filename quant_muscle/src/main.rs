use std::env;
use crossbeam::channel::unbounded;
use tokio::sync::broadcast;

// Module declarations mapping to your files
mod equities_ipc;
mod live_execution;
mod ui_server;
mod orderbook;
mod fx_state;
mod global_clock;

use equities_ipc::{ZeroMqBroker, TradeSignal};
use live_execution::BrokerAPI;
use ui_server::start_dashboard_server;

#[tokio::main]
async fn main() {
    println!("[RUST] Booting High-Frequency Execution Engine...");

    // Channel 1: Crossbeam (Lock-free thread communication from ZMQ to Execution Router)
    let (tx_exec, rx_exec) = unbounded::<TradeSignal>();
    
    // Channel 2: Tokio Broadcast (Async communication from Execution Router to Next.js UI)
    let (tx_ui, _) = broadcast::channel::<TradeSignal>(100);

    // 1. Initialize and spawn the ZeroMQ IPC Listener (Talks to Python ML)
    let zmq_broker = ZeroMqBroker::new(tx_exec);
    zmq_broker.start_pull_worker();

    // 2. Spawn the WebSocket Dashboard Server (Talks to Next.js UI)
    let tx_ui_clone = tx_ui.clone();
    tokio::spawn(async move {
        start_dashboard_server(tx_ui_clone.subscribe()).await;
    });

    // 3. Initialize the Live Broker API
    let broker = BrokerAPI::new();
    let mode = env::var("TRADING_MODE").unwrap_or_else(|_| "PAPER".to_string());

    println!("[RUST] Execution Router Online. Mode: {}", mode);

    // 4. The Main Execution Loop
    while let Ok(signal) = rx_exec.recv() {
        // Instantly forward the signal to the UI dashboard
        let _ = tx_ui.send(signal.clone());

        // Handle capital execution
        if mode == "LIVE" {
            broker.execute_live_trade(&signal.symbol_id.to_string(), 1, signal.action == 1).await;
        } else {
            println!("[SIMULATION] Intercepted signal. Paper trading {} shares of ID {} at ₹{}", 
                     1, signal.symbol_id, signal.target_price);
        }
    }
}