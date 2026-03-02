use crossbeam::channel::Sender;
use std::thread;
use byteorder::{LittleEndian, ReadBytesExt};
use std::io::Cursor;
use std::env;

#[derive(Debug, Clone)]
pub struct TradeSignal {
    pub symbol_id: u32,
    pub action: u32,
    pub target_price: f64,
}

pub struct ZeroMqBroker {
    signal_sender: Sender<TradeSignal>,
}

impl ZeroMqBroker {
    pub fn new(signal_sender: Sender<TradeSignal>) -> Self {
        Self { signal_sender }
    }

    pub fn start_pull_worker(&self) {
        let sender = self.signal_sender.clone();
        let pull_address = env::var("ZMQ_PULL_SOCKET").unwrap_or_else(|_| "ipc:///tmp/trade_signals.ipc".to_string());
        
        thread::spawn(move || {
            let context = zmq::Context::new();
            let pull_socket = context.socket(zmq::PULL).unwrap();
            pull_socket.connect(&pull_address).expect("Failed to connect ZMQ PULL socket.");
            println!("[IPC] ZeroMQ Listener bound to {}", pull_address);

            loop {
                // Blocks with zero CPU utilization until Python pushes bytes
                if let Ok(msg) = pull_socket.recv_bytes(0) {
                    let mut cursor = Cursor::new(msg);
                    
                    // Unpack 16 bytes: 4 (u32) + 4 (u32) + 8 (f64)
                    if let (Ok(symbol_id), Ok(action), Ok(target_price)) = (
                        cursor.read_u32::<LittleEndian>(),
                        cursor.read_u32::<LittleEndian>(),
                        cursor.read_f64::<LittleEndian>()
                    ) {
                        let signal = TradeSignal { symbol_id, action, target_price };
                        let _ = sender.try_send(signal);
                    }
                }
            }
        });
    }
}