#include <Arduino.h>

#include "app/SmartVerseRuntime.h"

SmartVerse::SmartVerseRuntime runtime;

void setup() {
  Serial.begin(115200);
  delay(200);

  runtime.begin();
}

void loop() {
  runtime.loop();
}
