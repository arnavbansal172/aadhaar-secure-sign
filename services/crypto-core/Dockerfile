FROM gcc:latest AS builder

WORKDIR /build

# Install OpenSSL development headers
RUN apt-get update && apt-get install -y libssl-dev && rm -rf /var/lib/apt/lists/*

# Copy source files
COPY include/ include/
COPY src/ src/
COPY tests/ tests/
COPY Makefile .

# Build the shared library
RUN make

# Run tests
RUN make test && ./build/test_crypto

# Keep the builder as final stage for easy extraction
# Copy library to a well-known location
RUN cp build/libaadhaar_crypto.so /libaadhaar_crypto.so

CMD ["echo", "Library built at /libaadhaar_crypto.so"]
