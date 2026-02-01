# Microservices Application - Multi-VM Deployment

A complete Flask-based microservices architecture designed to run across 3 Virtual Machines, demonstrating service orchestration, inter-service communication, and distributed system principles.

## 🏗️ Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                         User/Client                          │
└───────────────────────────┬─────────────────────────────────┘
                            │
                            ▼
┌───────────────────────────────────────────────────────────────┐
│                    VM1 - Orchestrator                         │
│                   http://VM1:5001                             │
│  • Main entry point                                           │
│  • Coordinates requests to VM2 & VM3                          │
│  • Web dashboard                                              │
│  • Service health monitoring                                  │
└──────────────┬─────────────────────────┬──────────────────────┘
               │                         │
               ▼                         ▼
┌──────────────────────────┐  ┌──────────────────────────────┐
│  VM2 - User Service      │  │  VM3 - Product Service       │
│  http://VM2:5002         │  │  http://VM3:5003             │
│  • User management       │  │  • Product catalog           │
│  • User preferences      │  │  • Category management       │
│  • User CRUD operations  │  │  • Product CRUD operations   │
└──────────────────────────┘  └──────────────────────────────┘
```

## 📦 Services Description

### VM1: Orchestrator Service (Port 5001)
- **Purpose**: Main coordinator and entry point
- **Features**:
  - Interactive web dashboard
  - Health monitoring of all services
  - Request routing to VM2 and VM3
  - Orchestrated multi-service requests
  - Error handling and timeout management

### VM2: User Service (Port 5002)
- **Purpose**: User data management
- **Features**:
  - User CRUD operations
  - User preferences management
  - In-memory user database
  - RESTful API endpoints

### VM3: Product Service (Port 5003)
- **Purpose**: Product catalog management
- **Features**:
  - Product CRUD operations
  - Category-based filtering
  - Stock management
  - In-memory product database
  - RESTful API endpoints

## 🚀 Quick Start (Local Testing)

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Installation

1. **Clone or download the files**

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Start all services**
```bash
chmod +x start_local.sh
./start_local.sh
```

4. **Access the dashboard**
Open your browser to: http://localhost:5001

5. **Stop all services**
```bash
./stop_services.sh
```

## 🖥️ Multi-VM Deployment

### Step-by-Step Guide

#### 1. Prepare VMs
You need 3 VMs with:
- Ubuntu 20.04+ (or similar Linux)
- Python 3.8+
- Network connectivity between VMs
- Open firewall ports

#### 2. Deploy VM2 (User Service)

```bash
# Copy files
scp vm2_user_service.py requirements.txt user@VM2_IP:~/

# SSH to VM2
ssh user@VM2_IP

# Install dependencies
pip3 install -r requirements.txt

# Run service
python3 vm2_user_service.py
```

#### 3. Deploy VM3 (Product Service)

```bash
# Copy files
scp vm3_product_service.py requirements.txt user@VM3_IP:~/

# SSH to VM3
ssh user@VM3_IP

# Install dependencies
pip3 install -r requirements.txt

# Run service
python3 vm3_product_service.py
```

#### 4. Deploy VM1 (Orchestrator)

```bash
# Copy files
scp vm1_orchestrator.py requirements.txt user@VM1_IP:~/

# SSH to VM1
ssh user@VM1_IP

# Install dependencies
pip3 install -r requirements.txt

# Set environment variables (replace with actual IPs)
export VM2_URL="http://192.168.1.100:5002"
export VM3_URL="http://192.168.1.101:5003"

# Run service
python3 vm1_orchestrator.py
```

#### 5. Configure Firewall

On each VM:
```bash
# VM1
sudo ufw allow 5001/tcp

# VM2
sudo ufw allow 5002/tcp

# VM3
sudo ufw allow 5003/tcp
```

## 🧪 Testing Your Deployment

### Automated Testing

```bash
# Update VM URLs in test_services.py, then run:
python3 test_services.py
```

### Manual Testing

#### Test Individual Services

```bash
# VM2 - Get all users
curl http://VM2_IP:5002/api/users

# VM3 - Get all products
curl http://VM3_IP:5003/api/products

# VM1 - Health check all services
curl http://VM1_IP:5001/api/health/all
```

#### Test Orchestrated Requests

```bash
# Get user and recommended products
curl http://VM1_IP:5001/api/orchestrate/user-products/1
```

## 📋 API Endpoints

### VM1 - Orchestrator

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Web dashboard |
| GET | `/api/health` | Orchestrator health |
| GET | `/api/health/all` | All services health |
| GET | `/api/user/<id>` | Get user via VM2 |
| GET | `/api/product/<id>` | Get product via VM3 |
| GET | `/api/orchestrate/user-products/<id>` | Coordinated request |

### VM2 - User Service

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/health` | Service health |
| GET | `/api/users` | Get all users |
| GET | `/api/user/<id>` | Get user by ID |
| POST | `/api/user` | Create new user |
| GET | `/api/user/<id>/preferences` | Get preferences |
| PUT | `/api/user/<id>/preferences` | Update preferences |

### VM3 - Product Service

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/health` | Service health |
| GET | `/api/products` | Get all products |
| GET | `/api/product/<id>` | Get product by ID |
| POST | `/api/product` | Create new product |
| GET | `/api/products/category/<name>` | Get by category |
| PUT | `/api/product/<id>/stock` | Update stock |
| GET | `/api/categories` | Get all categories |

## 🐳 Docker Deployment (Alternative)

For containerized deployment:

```bash
# Build and start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

## 📁 Project Files

```
.
├── vm1_orchestrator.py          # VM1 service code
├── vm2_user_service.py          # VM2 service code
├── vm3_product_service.py       # VM3 service code
├── requirements.txt             # Python dependencies
├── start_local.sh               # Local testing script
├── stop_services.sh             # Stop services script
├── test_services.py             # Automated test script
├── docker-compose.yml           # Docker compose config
├── Dockerfile.orchestrator      # VM1 Dockerfile
├── Dockerfile.user              # VM2 Dockerfile
├── Dockerfile.product           # VM3 Dockerfile
├── DEPLOYMENT.md                # Detailed deployment guide
├── SYSTEMD_SERVICES.md          # Production service setup
└── README.md                    # This file
```

## 🔧 Configuration

### Environment Variables (VM1)

```bash
# Required for VM1 to communicate with other services
export VM2_URL="http://VM2_IP_ADDRESS:5002"
export VM3_URL="http://VM3_IP_ADDRESS:5003"
```

### For Production (Systemd)

See `SYSTEMD_SERVICES.md` for setting up services with systemd for:
- Automatic restart on failure
- Start on boot
- Centralized logging

## 🐛 Troubleshooting

### Service Connection Issues

**Problem**: `Failed to connect to VM2/VM3`

**Solutions**:
1. Verify services are running: `ps aux | grep python`
2. Check firewall: `sudo ufw status`
3. Test connectivity: `curl http://VM2_IP:5002/api/health`
4. Verify environment variables: `echo $VM2_URL`

### Port Already in Use

**Problem**: `Address already in use`

**Solution**:
```bash
# Find process
sudo lsof -i :5001

# Kill process
kill -9 <PID>
```

### Module Not Found

**Problem**: `ModuleNotFoundError: No module named 'flask'`

**Solution**:
```bash
pip3 install -r requirements.txt
```

## 🎓 Educational Value

This project demonstrates:

1. **Microservices Architecture**
   - Service separation by responsibility
   - Independent deployment
   - Loose coupling

2. **Distributed Systems**
   - Inter-service communication
   - Network error handling
   - Service discovery

3. **RESTful APIs**
   - HTTP methods (GET, POST, PUT)
   - JSON data exchange
   - Status codes

4. **DevOps Practices**
   - Multi-environment deployment
   - Service orchestration
   - Health monitoring

## 🔐 Security Considerations

For production deployment, consider:
- Add authentication/authorization
- Use HTTPS/TLS
- Implement rate limiting
- Add input validation
- Use environment-specific configs
- Secure sensitive data

## 📈 Scaling Options

- **Horizontal**: Run multiple instances of each service
- **Load Balancing**: Add nginx or HAProxy
- **Database**: Replace in-memory with PostgreSQL/MongoDB
- **Caching**: Add Redis for frequently accessed data
- **Message Queue**: Add RabbitMQ for async communication

## 🤝 Contributing

Feel free to:
- Add new endpoints
- Improve error handling
- Add authentication
- Implement databases
- Create frontend clients

## 📄 License

This project is provided as-is for educational purposes.

## 📞 Support

For issues or questions:
1. Check the troubleshooting section
2. Review service logs
3. Test each service individually
4. Verify network connectivity

---

**Happy Learning! 🚀**
