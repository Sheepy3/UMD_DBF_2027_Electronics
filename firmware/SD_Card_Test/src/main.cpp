#include <Arduino.h>
#include <SPI.h>
#include <SdFat.h>
#include <cstring>

namespace {
constexpr uint8_t kClock = 2;
constexpr uint8_t kMosi = 3;
constexpr uint8_t kMiso = 4;
constexpr uint8_t kChipSelect = 5;
constexpr char kTestPath[] = "/PICO_SD.TMP";
constexpr char kPayload[] = "RP2040 microSD write/read test\n";
constexpr size_t kPayloadSize = sizeof(kPayload) - 1;

SdFs card;

bool writeAndVerify(FsBaseFile& file) {
    const size_t written = file.write(kPayload, kPayloadSize);
    const bool closed = file.close();
    if (written != kPayloadSize || !closed) {
        Serial.println("FAIL: writing or closing the test file failed.");
        return false;
    }

    if (!file.open(&card, kTestPath, O_RDONLY)) {
        Serial.println("FAIL: could not reopen the test file.");
        return false;
    }

    char readback[kPayloadSize];
    const int bytesRead = file.read(readback, sizeof(readback));
    const bool correctSize = file.fileSize() == kPayloadSize;
    const bool readClosed = file.close();
    if (bytesRead != static_cast<int>(kPayloadSize) || !correctSize || !readClosed ||
        std::memcmp(readback, kPayload, kPayloadSize) != 0) {
        Serial.println("FAIL: test file readback did not match.");
        return false;
    }
    return true;
}

void testCard() {
    const SdSpiConfig config(kChipSelect, SHARED_SPI, SD_SCK_MHZ(4), &SPI);
    if (!card.begin(config)) {
        Serial.println("FAIL: could not initialize the card or mount its filesystem.");
        card.initErrorPrint(&Serial);
        card.end();
        return;
    }

    FsBaseFile file;
    // Exclusive creation protects any existing file with the same name.
    if (!file.open(&card, kTestPath, O_WRONLY | O_CREAT | O_EXCL)) {
        Serial.println("FAIL: could not create /PICO_SD.TMP. Check for an existing file or a full card.");
        card.end();
        return;
    }

    const bool verified = writeAndVerify(file);
    const bool removed = card.remove(kTestPath);
    card.end();
    if (!removed) {
        Serial.println("FAIL: could not remove /PICO_SD.TMP.");
    }
    if (verified && removed) {
        Serial.println("PASS: microSD mounted, wrote and verified the test file, then removed it.");
    }
}
}  // namespace

void setup() {
    Serial.begin(115200);
    SPI.setSCK(kClock);
    SPI.setTX(kMosi);
    SPI.setRX(kMiso);
}

void loop() {
    if (Serial.read() == 't') {
        testCard();
    }
    delay(10);
}
