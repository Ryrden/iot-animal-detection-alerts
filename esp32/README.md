# How to run

Platformio não esta funcionando corretamente, é mais seguro utilizar a IDE do arduino.

Na IDE Do arduino vá para File > Preferences > Settings e adicione a seguinte url no campo `Additional boards manager URLs`: `https://raw.githubusercontent.com/espressif/arduino-esp32/gh-pages/package_esp32_index.json`

Em seguida, baixe o ESP32 by Espressif Systems (versão 3.0.0) através do Board Manager e escolha o board 
`Ai Thinker ESP32-CAM`.

Na aba Library Manager, será necessário baixar a biblioteca `esp32cam by junxiao Shi`.

Ainda na aba do Library Manager, baixe também a biblioteca `PubSubClient by Nick O'Leary`.

Assim, o código [main.cpp](src/main.cpp) deve funcionar corretamente.

TBD: Fazer tudo isso funcionar sem a IDE do Arduino, apenas utilizando o platformio.ini
