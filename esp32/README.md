# How to run

Platformio não ta funcionando corretamente, tem q usar a IDE do arduino.

Na IDE Do arduino você vai em File > Preferences > Settings e adiciona a segunite url no campo `Additional boards manager URLs`: `https://raw.githubusercontent.com/espressif/arduino-esp32/gh-pages/package_esp32_index.json`

Em seguida, vc baixa o ESP32 by Espressif Systems (versão 3.0.0) através do Board Manager e escolha o board `Ai Thinker ESP32-CAM`.

Alem disso, na aba Library Manager, você precisa baixar a biblioteca `esp32cam by junxiao Shi`.

Assim, o código [main.cpp](src/main.cpp) deve funcionar corretamente.

TBD: Fazer tudo isso funcionar sem a IDE do Arduino, apenas utilizando o platformio.ini