import { Server } from 'node:net';

// Playground currently binds its preview server to all interfaces by default.
const previewPort = Number(process.argv.find(arg => arg.startsWith('--port='))?.slice(7));
const listen = Server.prototype.listen;
Server.prototype.listen = function (port, ...options) {
    if (port !== previewPort) return listen.call(this, port, ...options);
    if (typeof options[0] === 'string') options.shift();
    return listen.call(this, port, '127.0.0.1', ...options);
};


