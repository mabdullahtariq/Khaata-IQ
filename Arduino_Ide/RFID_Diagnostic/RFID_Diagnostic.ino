// ============================================================
// Khaata IQ RFID Diagnostic Sketch
// ============================================================
//
// PURPOSE
// This is a standalone, hardware-only test sketch. It exists to
// isolate and verify the RFID reader + LCD + LED + buzzer behavior
// completely independently of the Khaata IQ Python application, so
// that hardware/firmware issues can be told apart from application
// issues.
//
// This sketch intentionally does NOT use:
//   - Python
//   - SQLite / any database
//   - Khaata IQ's serial feedback (K/U) protocol
//   - Application-side scan cooldowns
//
// "Known" / "unknown" card testing is done with a small hardcoded
// UID string below (KNOWN_UID) - not a database lookup of any kind.
// Edit KNOWN_UID to match one of your own physical test cards, then
// any other card will show as "Unknown Card".
//
// STATE MACHINE
//   WAITING_FOR_CARD   - idle, showing "Khaata IQ RFID / Scan Card",
//                        polling for a new card.
//   DISPLAYING_RESULT  - "Card Found" / "Unknown Card" + UID is shown
//                        for RESULT_DISPLAY_MS. Nothing else may
//                        overwrite the LCD during this state.
//   WAITING_FOR_REMOVAL- the card has just been released (halted);
//                        returns to WAITING_FOR_CARD once nothing
//                        answers a fresh presence check.
//
// A NOTE ON "REMOVAL" DETECTION (please read before testing):
// The MFRC522 / ISO14443-A protocol does not let a reader ask "is
// the specific card I already read still physically sitting here?".
// Once a card has been read and halted (PICC_HaltA), it stops
// answering the plain "is anything here" request (REQA) - regardless
// of whether it was physically removed or is still resting on the
// reader. Only lifting/repositioning the card (which drops and
// re-establishes its RF coupling) makes it answer again. This is
// standard behavior for essentially all consumer MFRC522 projects,
// and it is what makes "leaving the card on the reader does not
// repeatedly trigger scans" work reliably. WAITING_FOR_REMOVAL is
// still implemented as its own explicit state (rather than jumping
// straight back to WAITING_FOR_CARD) so the LED/buzzer/LCD cleanup
// has one clear, single place to live.
// ============================================================

#include <SPI.h>
#include <MFRC522.h>
#include <LiquidCrystal.h>

// ---- Pins (unchanged from the existing wiring) ----
#define SS_PIN 10
#define RST_PIN 9

#define RED_LED A0
#define GREEN_LED A1
#define BUZZER A2

MFRC522 rfid(SS_PIN, RST_PIN);
LiquidCrystal lcd(7, 6, 5, 4, 3, 2);

// ---- "Known card" test list (hardware-only, no database) ----
// Format matches readUidString(): uppercase hex byte pairs separated
// by single spaces, e.g. "04 A3 F2 1B". Replace with your test card.
const char *KNOWN_UID = "04 A3 F2 1B";

// ---- State machine ----
enum RfidState {
    WAITING_FOR_CARD,
    DISPLAYING_RESULT,
    WAITING_FOR_REMOVAL
};

RfidState state = WAITING_FOR_CARD;

unsigned long resultDisplayStart = 0;
const unsigned long RESULT_DISPLAY_MS = 2500; // ~2.5s, per spec

void setup()
{
    Serial.begin(9600); // diagnostic-only printout, not read by any app

    SPI.begin();
    rfid.PCD_Init();

    lcd.begin(16, 2);

    pinMode(RED_LED, OUTPUT);
    pinMode(GREEN_LED, OUTPUT);
    pinMode(BUZZER, OUTPUT);

    digitalWrite(RED_LED, LOW);
    digitalWrite(GREEN_LED, LOW);

    showIdleScreen();

    Serial.println(F("RFID diagnostic ready."));
}

void loop()
{
    switch (state)
    {
        case WAITING_FOR_CARD:
            handleWaitingForCard();
            break;

        case DISPLAYING_RESULT:
            handleDisplayingResult();
            break;

        case WAITING_FOR_REMOVAL:
            handleWaitingForRemoval();
            break;
    }
}

// ------------------------------------------------------------
// WAITING_FOR_CARD
// ------------------------------------------------------------
void handleWaitingForCard()
{
    if (!rfid.PICC_IsNewCardPresent())
        return;

    if (!rfid.PICC_ReadCardSerial())
        return;

    String uid = readUidString();
    bool known = (uid == String(KNOWN_UID));

    Serial.print(F("Scanned: "));
    Serial.print(uid);
    Serial.println(known ? F(" (known)") : F(" (unknown)"));

    showResult(uid, known);

    resultDisplayStart = millis();
    state = DISPLAYING_RESULT;

    // Deliberately NOT halting yet - PICC_HaltA() happens once the
    // display window ends (handleDisplayingResult), which is also
    // the natural point to release the card back to the field.
}

// ------------------------------------------------------------
// DISPLAYING_RESULT
//
// The LCD/LED/buzzer state set in showResult() is left completely
// alone here - nothing in this state may overwrite it early. Only
// once the timer expires do we clean up and hand off to
// WAITING_FOR_REMOVAL.
// ------------------------------------------------------------
void handleDisplayingResult()
{
    if (millis() - resultDisplayStart < RESULT_DISPLAY_MS)
        return; // still within the display window - do nothing

    digitalWrite(RED_LED, LOW);
    digitalWrite(GREEN_LED, LOW);
    noTone(BUZZER);

    rfid.PICC_HaltA();
    rfid.PCD_StopCrypto1();

    state = WAITING_FOR_REMOVAL;
}

// ------------------------------------------------------------
// WAITING_FOR_REMOVAL
//
// See the big comment at the top of this file re: why this
// typically resolves on the very next check once the card has been
// halted - that is expected, correct behavior, not a bug.
// ------------------------------------------------------------
void handleWaitingForRemoval()
{
    if (rfid.PICC_IsNewCardPresent())
    {
        // Something is still answering right now - wait and re-check
        // next loop rather than returning to idle immediately.
        return;
    }

    showIdleScreen();
    state = WAITING_FOR_CARD;
}

// ------------------------------------------------------------
// DISPLAY / FEEDBACK HELPERS
// ------------------------------------------------------------
void showResult(String uid, bool known)
{
    lcd.clear();

    if (known)
    {
        lcd.print("Card Found");

        digitalWrite(RED_LED, LOW);
        digitalWrite(GREEN_LED, HIGH);

        tone(BUZZER, 1000, 120); // one short beep
    }
    else
    {
        lcd.print("Unknown Card");

        digitalWrite(GREEN_LED, LOW);
        digitalWrite(RED_LED, HIGH);

        // Two short beeps, clearly distinguishable from the single
        // success beep. The only intentionally-blocking delay in
        // this sketch, and only on the rare "unknown card" path.
        tone(BUZZER, 600, 100);
        delay(120);
        tone(BUZZER, 600, 100);
    }

    lcd.setCursor(0, 1);
    lcd.print(uid);
}

void showIdleScreen()
{
    lcd.clear();
    lcd.print("Khaata IQ RFID");
    lcd.setCursor(0, 1);
    lcd.print("Scan Card");
}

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
