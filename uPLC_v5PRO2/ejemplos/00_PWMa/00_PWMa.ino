// Test manual - Arduino
void setup() {
  pinMode(3, OUTPUT);  // Q1
  pinMode(5, OUTPUT);  // Q3
  pinMode(A6, INPUT);  // A0
}

void loop() {
  uint8_t duty = map(analogRead(A6), 0, 1023, 0, 255);
  
  bool btn1 = digitalRead(2);
  bool btn2 = digitalRead(13);
  
  if (btn2) analogWrite(5, duty);   // Q3
  if (btn1) analogWrite(3, duty);  // Q1
}