FROM rust:1.83-bookworm as builder
WORKDIR /usr/src/quant_muscle
RUN apt-get update && apt-get install -y pkg-config libzmq3-dev
COPY Cargo.toml .
RUN mkdir src && echo "fn main() {}" > src/main.rs
RUN cargo build --release
RUN rm -rf src
COPY src ./src
RUN touch src/main.rs && cargo build --release

FROM debian:bookworm-slim
RUN apt-get update && apt-get install -y libzmq3-dev ca-certificates && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY --from=builder /usr/src/quant_muscle/target/release/quant_muscle .
EXPOSE 8765
CMD ["./quant_muscle"]