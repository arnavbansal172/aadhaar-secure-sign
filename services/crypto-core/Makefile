# Aadhaar Secure Crypto Library - Makefile
# Builds libaadhaar_crypto.so for FFI integration

CC = gcc
CFLAGS = -Wall -Wextra -fPIC -O2 -I./include
LDFLAGS = -shared -lcrypto -lssl

SRC_DIR = src
INCLUDE_DIR = include
BUILD_DIR = build

TARGET = $(BUILD_DIR)/libaadhaar_crypto.so

SOURCES = $(wildcard $(SRC_DIR)/*.c)
OBJECTS = $(SOURCES:$(SRC_DIR)/%.c=$(BUILD_DIR)/%.o)

.PHONY: all clean test

all: $(TARGET)

$(BUILD_DIR):
	mkdir -p $(BUILD_DIR)

$(BUILD_DIR)/%.o: $(SRC_DIR)/%.c | $(BUILD_DIR)
	$(CC) $(CFLAGS) -c $< -o $@

$(TARGET): $(OBJECTS)
	$(CC) $(LDFLAGS) -o $@ $^

# Simple test binary
test: $(TARGET)
	$(CC) -Wall -I./include -L./build -Wl,-rpath,./build -o $(BUILD_DIR)/test_crypto tests/test_signer.c -laadhaar_crypto -lcrypto

clean:
	rm -rf $(BUILD_DIR)

# Install to system (requires sudo)
install: $(TARGET)
	cp $(TARGET) /usr/local/lib/
	cp $(INCLUDE_DIR)/aadhaar_crypto.h /usr/local/include/
	ldconfig
