const http = require("http")
const fs = require("fs")
const WebSocket = require("ws")

// Servidor HTTP simples para servir o cliente.html
const server = http.createServer((req, res) => {
    if (req.url === "/") {
        fs.readFile(__dirname + "/cliente.html", (err, data) => {
            if (err) {
                res.writeHead(500)
                return res.end("Erro ao carregar o cliente.html")
            }
            res.writeHead(200, {
                "Content-Type": "text/html"
            })
            res.end(data)
        })
    } else {
        res.writeHead(404)
        res.end("Not found")
    }
})

// Servidor WebSocket compartilhando a mesma porta
const wss = new WebSocket.Server({
    server
})

let clients = []
let pendingMessages = {} // Rastreia ACKs pendentes por ID de mensagem

wss.on("connection", (ws) => {
    console.log("Novo cliente conectado")
    clients.push(ws)

    ws.on("message", (message) => {
        let data = JSON.parse(message)

        if (data.type === "join") {
            ws.group = data.group
            console.log("Cliente entrou no grupo:", data.group)
        }

        if (data.type === "msg") {
            console.log("Mensagem recebida:", data.msg)

            // Destinatarios: mesmo grupo, conexao aberta, exceto quem enviou
            const targets = clients.filter(c => c.group === data.group && c.readyState === WebSocket.OPEN && c !== ws)

            if (targets.length === 0) {
                ws.send(JSON.stringify({
                    type: "status",
                    id: data.id,
                    status: "Falha (grupo vazio)"
                }))
                return
            }

            // Registra quantos ACKs precisam chegar
            pendingMessages[data.id] = {
                expected: targets.length,
                received: 0,
                sender: ws,
                timer: setTimeout(() => {
                    if (pendingMessages[data.id]) {
                        ws.send(JSON.stringify({
                            type: "status",
                            id: data.id,
                            status: "Falha (timeout)"
                        }))
                        delete pendingMessages[data.id]
                    }
                }, 5000)
            }

            targets.forEach(client => {
                client.send(JSON.stringify({
                    type: "msg",
                    id: data.id,
                    msg: data.msg
                }))
            })
        }

        if (data.type === "ack") {
            let p = pendingMessages[data.id]
            if (p) {
                p.received++
                console.log(`[ACK] msg ${data.id}: ${p.received}/${p.expected}`)
                if (p.received === p.expected) {
                    clearTimeout(p.timer)
                    p.sender.send(JSON.stringify({
                        type: "status",
                        id: data.id,
                        status: "Entregue"
                    }))
                    delete pendingMessages[data.id]
                }
            }
        }
    })

    ws.on("close", () => {
        console.log("Cliente desconectado")
        clients = clients.filter(c => c !== ws)
    })
})

const PORT = 8080
server.listen(PORT, "0.0.0.0", () => {
    const redes = Object.values(require('os').networkInterfaces())
        .flat()
        .filter(i => i.family === 'IPv4' && !i.internal)

    console.log(`\nServidor rodando!`)
    console.log(`Acesse na sua máquina: http://localhost:${PORT}`)
    if (redes.length > 0) {
        console.log(`Para as outras 3 máquinas acessarem, envie este link para elas: http://${redes[0].address}:${PORT}`)
    }
})