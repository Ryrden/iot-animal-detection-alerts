import express from 'express';
import mqtt from 'mqtt';

const app = express();

// Configurações do MQTT
const mqttBroker = 'mqtt://andromeda.lasdpc.icmc.usp.br:1883';
const mqttTopic = 'test';

const mqttClient = mqtt.connect(mqttBroker);

mqttClient.on('connect', () => {
  console.log('Conectado ao broker MQTT!');
});

mqttClient.on('error', (error) => {
  console.error('Erro ao conectar ao broker MQTT:', error);
});

app.use((req, res, next) => {
  console.log('Requisição:', req.method, req.originalUrl);
  next();
});

// Middleware de CORS
app.use(function(req, res, next) {
  res.header('Access-Control-Allow-Origin', '*');
  res.header('Access-Control-Allow-Headers', 'Origin, X-Requested-With, Content-Type, Accept');
  res.header('Access-Control-Expose-Headers', 'Set-Cookie');
  next();
});

// Mapeamento do post /robot/move que enviará a ação a ser realizada pelo robô para o tópico MQTT
app.post('/robot/move', async (req, res) => {
  const directions = ["forward", "backward", "right", "left"];
  const direction = req.query.direction;

  if (direction != null && directions.includes(direction)) {
    try {
      // Produzir mensagem para o tópico MQTT
      mqttClient.publish(mqttTopic, direction, (error) => {
        if (error) {
          throw error;
        }
        // Se a mensagem for enviada com sucesso, retornar status 200
        res.status(200).json({
          msg: `Moving ${direction}.`
        });
      });
    } catch (error) {
      // Se ocorrer um erro ao enviar a mensagem para o MQTT, retornar status 500
      console.error('Error sending message to MQTT:', error);
      res.status(500).json({
        error: 'Error sending message to MQTT, check logs.'
      });
    }
  } else {
    res.status(400).json({
      error: 'Invalid direction. The direction must be in ["forward", "backward", "left", "right"].'
    });
  }
});

app.listen(6058, () => {
  console.log('Servidor rodando na porta 6058');
});