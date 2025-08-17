import express from 'express';
import mqtt from 'mqtt';

const app = express();

// Configurações do MQTT
const mqttBroker = 'mqtt://andromeda.lasdpc.icmc.usp.br:5273';
const mqttTopic = 'test';

const mqttClient = mqtt.connect(mqttBroker);


// Se inscrever no tópico "mqttTopic"
mqttClient.on('connect', () => {
  console.log('Conectado ao broker MQTT!');

  mqttClient.subscribe(mqttTopic, (err) => {
    if (!err) {
      console.log(`Inscrito no tópico: ${mqttTopic}`);
    } else {
      console.error("Erro ao se inscrever:", err);
    }
  });
});

mqttClient.on('error', (error) => {
  console.error('Erro ao conectar ao broker MQTT:', error);
});

app.use((req, res, next) => {
  console.log('Requisição:', req.method, req.originalUrl);
  next();
});

// JSON parser
app.use(express.json());

// Middleware de CORS
app.use(function(req, res, next) {
  res.header('Access-Control-Allow-Origin', '*');
  res.header('Access-Control-Allow-Headers', 'Origin, X-Requested-With, Content-Type, Accept');
  res.header('Access-Control-Expose-Headers', 'Set-Cookie');
  next();
});

const fake_db = []

// Coloca a mensagem recebida em um DB 
mqttClient.on("message", (topic, message) => {
  console.log(`Mensagem recebida no tópico ${topic}: ${message.toString()}`);
    
  fake_db.push({
    topic: topic,
    message: message.toString(),
    timestamp: new Date().toISOString()
  });
})

  // "camera_id": "cam01",
  // "ts_ms": 1755425678123,
  // "species": "capivara",
  // "confidence": 0.87,
app.post('/messages', (req, res) => {
  const { camera_id, ts_ms, specie, confidence } = req.body;

  mqttClient.publish(mqttTopic, JSON.stringify({
    camera_id,
    ts_ms,
    specie,
    confidence
  }));
  res.status(200).json({ message: 'Mensagem publicada com sucesso!' });
})

// Mapeamento do GET /messages
app.get('/messages', async (req, res) => {
    if (fake_db.length === 0) {
      return res.status(404).json({ error: "Nenhuma mensagem encontrada" });
    }
  
    const lastMessage = fake_db[fake_db.length - 1];
    return res.json(lastMessage);
});

app.listen(5173, () => {
  console.log('Servidor rodando na porta 5173');
});