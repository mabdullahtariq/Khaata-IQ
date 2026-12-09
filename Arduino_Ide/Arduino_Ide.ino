// ============================================================
// Khaata IQ RFID Reader Firmware
// ============================================================
//
// Wiring:
//   RC522  SDA/SS -> D10, RST -> D9, SCK/MOSI/MISO -> hardware SPI
//   LCD    RS -> D7, E -> D6, D4 -> D5, D5 -> D4, D6 -> D3, D7 -> D2
//   LEDs   Red -> A0, Green -> A1
//   Buzzer -> A2
//
// SERIAL PROTOCOL (this is what Python's RFIDService expects):
//   On boot, once:              "Khaata IQ RFID Ready"
//   On every card scan:         "RFID Read: <UID>"
//                                e.g. "RFID Read: 91 A0 C6 01"
//
// The "RFID Read: " prefix lets the boot message and any other
// stray text be told apart from an actual UID line unambiguously -
// Python matches on that literal prefix. See
// Python/services/rfid_service.py's _extract_uid().
// ============================================================

#include <SPI.h>
#include <MFRC522.h>
#include <LiquidCrystal.h>

#define SS_PIN 10
#define RST_PIN 9

#define RED_LED A0
#define GREEN_LED A1
#define BUZZER A2

MFRC522 rfid(SS_PIN, RST_PIN);
LiquidCrystal lcd(7, 6, 5, 4, 3, 2);

// ------------------------------------------------------------
// STATE
// ------------------------------------------------------------
enum RfidState {
    IDLE,              // "Khaata IQ RFID / Scan Card", red LED blinking
    DISPLAYING_RESULT  // "Card Detected / <UID>", green LED on
};

RfidState state = IDLE;

unsigned long resultDisplayStart = 0;
const unsigned long RESULT_DISPLAY_MS = 2500; // ~2.5s, per spec (2-3s)

// Idle-state red LED blink (non-blocking, millis()-based).
unsigned long lastBlinkToggle = 0;
const unsigned long BLINK_INTERVAL_MS = 400;
bool redLedOn = false;

// ------------------------------------------------------------
// RESCAN DEBOUNCE
//
// Time-windowed, NOT a permanent lastUID lock: the same uid is only
// suppressed if re-read within RESCAN_COOLDOWN_MS. A card resting
// continuously on the reader gets halted after its first read (see
// loop()), and a halted ISO14443-A card does not answer the plain
// presence check (REQA) again until it is physically lifted and
// re-presented - so in practice the same card can always be
// scanned again after being removed, while a momentary read
// "flicker" from a stationary card is absorbed by this window.
// ------------------------------------------------------------
String lastUID = "";
unsigned long lastScanTime = 0;
const unsigned long RESCAN_COOLDOWN_MS = 1500;

void setup()
{
    Serial.begin(9600);

    SPI.begin();
    rfid.PCD_Init();

    lcd.begin(16, 2);

    pinMode(RED_LED, OUTPUT);
    pinMode(GREEN_LED, OUTPUT);
    pinMode(BUZZER, OUTPUT);

    digitalWrite(RED_LED, LOW);
    digitalWrite(GREEN_LED, LOW);

    showIdleScreen();

    // One-time boot line. Not a UID - Python must not (and does not)
    // mistake this for a scan.
    Serial.println("Khaata IQ RFID Ready");
}

void loop()
{
    if (state == IDLE)
        updateIdleBlink();
    else
        checkResultTimeout();

    if (!rfid.PICC_IsNewCardPresent())
        return;

    if (!rfid.PICC_ReadCardSerial())
        return;

    String uid = readUidString();

    unsigned long now = millis();

    bool isRepeatWithinCooldown =
        (uid == lastUID) && (now - lastScanTime < RESCAN_COOLDOWN_MS);

    if (!isRepeatWithinCooldown)
    {
        lastUID = uid;
        lastScanTime = now;

        handleNewScan(uid);
    }

    rfid.PICC_HaltA();
    rfid.PCD_StopCrypto1();
}

// ------------------------------------------------------------
// UID READING - uppercase, space-separated hex byte pairs, e.g.
// "91 A0 C6 01". Must match the format stored in Khaata IQ's
// products.rfid_uid column exactly (lookup is a plain string match).
// ------------------------------------------------------------
String readUidString()
{
    String uid = "";

    for (byte i = 0; i < rfid.uid.size; i++)
    {
        if (rfid.uid.uidByte[i] < 0x10)
            uid += "0";

        uid += String(rfid.uid.uidByte[i], HEX);

        if (i != rfid.uid.size - 1)
            uid += " ";
    }

    uid.toUpperCase();

    return uid;
}

// ------------------------------------------------------------
// NEW SCAN
// ------------------------------------------------------------
void handleNewScan(String uid)
{
    Serial.print("RFID Read: ");
    Serial.println(uid);

    lcd.clear();
    lcd.print("Card Detected");
    lcd.setCursor(0, 1);
    lcd.print(uid);

    digitalWrite(RED_LED, LOW);
    digitalWrite(GREEN_LED, HIGH);
    tone(BUZZER, 1000, 120); // one short "success" beep

    state = DISPLAYING_RESULT;
    resultDisplayStart = millis();
}

// ------------------------------------------------------------
// Returns to idle once the result has been shown for the full
// display window. millis()-based, so the main loop never blocks -
// the reader keeps polling for cards the entire time.
// ------------------------------------------------------------
void checkResultTimeout()
{
    if (millis() - resultDisplayStart >= RESULT_DISPLAY_MS)
    {
        showIdleScreen();
        state = IDLE;
    }
}

// ------------------------------------------------------------
// Non-blocking red LED blink while idle/waiting for a card.
// ------------------------------------------------------------
void updateIdleBlink()
{
    if (millis() - lastBlinkToggle >= BLINK_INTERVAL_MS)
    {
        lastBlinkToggle = millis();
        redLedOn = !redLedOn;
        digitalWrite(RED_LED, redLedOn ? HIGH : LOW);
    }
}

void showIdleScreen()
{
    lcd.clear();
    lcd.print("Khaata IQ RFID");
    lcd.setCursor(0, 1);
    lcd.print("Scan Card");

    digitalWrite(GREEN_LED, LOW);
    noTone(BUZZER);

    // Let updateIdleBlink() take over the red LED from here - reset
    // so blinking restarts cleanly (LED off, timer zeroed) rather
    // than possibly resuming mid-cycle.
    digitalWrite(RED_LED, LOW);
    redLedOn = false;
    lastBlinkToggle = millis();
}
