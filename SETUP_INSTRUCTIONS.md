# 🚀 CodeMentor AI - Setup Instructions
## *Quick Start Guide for HackOmatic 2025 Judges*

---

## ⚡ **Quick Demo Access**

### **Option 1: Live Demo (Recommended)**
🌐 **Live URL**: [Your deployed URL here]
- **Student Demo Account**: `student@demo.com` / `demo123`
- **Teacher Demo Account**: `teacher@demo.com` / `demo123`

### **Option 2: Local Setup (5 minutes)**
Follow the instructions below for local installation.

---

## 🛠 **Local Installation**

### **Prerequisites**
- **Python 3.7+** (Tested on Python 3.8-3.13)
- **Git** (for cloning repository)
- **Web Browser** (Chrome, Firefox, Safari, Edge)

### **Step 1: Clone Repository**
```bash
git clone https://github.com/DATAMAN003/CodeMentorAI-for-HackOmatic.git
cd CodeMentorAI-for-HackOmatic
```

### **Step 2: Install Dependencies**
```bash
# Install required packages
pip install -r requirements.txt

# Or use virtual environment (recommended)
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### **Step 3: Run Application**
```bash
python run.py
```

### **Step 4: Access Application**
- Open browser to: `http://localhost:5000`
- **Demo Accounts Available:**
  - **Student**: `student@demo.com` / `demo123`
  - **Teacher**: `teacher@demo.com` / `demo123`

---

## 🎯 **Demo Walkthrough**

### **For Judges - Recommended Demo Flow:**

#### **1. Student Experience (2 minutes)**
1. **Login** as student (`student@demo.com` / `demo123`)
2. **Go to Editor** → Click "Editor" in navigation
3. **Try Example Code** → Click "Function with Errors" button
4. **Run Analysis** → Click "Smart Analysis" button
5. **See AI Teaching** → Notice educational feedback, not just error messages
6. **Test Language Detection** → Paste JavaScript code, see auto-detection
7. **Use Switch Button** → Click the "Switch to JAVASCRIPT" button

#### **2. Teacher Experience (2 minutes)**
1. **Login** as teacher (`teacher@demo.com` / `demo123`)
2. **View Dashboard** → See class analytics and student patterns
3. **Check Error Patterns** → Notice AI-identified common mistakes
4. **Student Progress** → View individual student insights
5. **Real-time Monitoring** → See how AI tracks learning

#### **3. Multi-Agent Demo (1 minute)**
1. **Open Two Browser Windows** → Student and Teacher views
2. **Submit Code as Student** → Watch real-time updates
3. **See Teacher Analytics Update** → Autonomous agent coordination
4. **Notice Pattern Recognition** → AI identifies learning trends

---

## 🔧 **Technical Architecture**

### **Project Structure**
```
codementor-ai/
├── codementor_ai/          # Main application package
│   ├── __init__.py         # Flask app factory
│   ├── routes.py           # Web routes and API endpoints
│   ├── database.py         # Database management
│   ├── ai_engine.py        # Multi-agent AI system
│   └── utils.py            # Helper functions
├── templates/              # HTML templates
│   ├── base.html           # Base template
│   ├── editor.html         # Code editor interface
│   ├── student_dashboard.html
│   └── teacher_dashboard.html
├── requirements.txt        # Python dependencies
├── run.py                 # Application entry point
└── codementor.db          # SQLite database (auto-created)
```

### **Key Components**

#### **Multi-Agent AI System** (`ai_engine.py`)
- **Teaching Agent**: Provides educational feedback
- **Analytics Agent**: Identifies learning patterns
- **Language Detection Agent**: Auto-detects programming languages
- **Collaboration Agent**: Coordinates teacher-student insights

#### **Web Interface** (`routes.py`)
- **Student Routes**: Code editor, progress tracking
- **Teacher Routes**: Class analytics, student monitoring
- **API Routes**: AI analysis, hint generation, progress data

#### **Database Schema** (`database.py`)
- **Users**: Student/teacher accounts with roles
- **Submissions**: Code submissions and AI analysis
- **Progress**: Learning analytics and patterns
- **Error Patterns**: AI-identified common mistakes

---

## 🧪 **Testing the Agentic AI Features**

### **Autonomous Decision-Making**
1. **Submit beginner code** → AI uses simple explanations
2. **Submit advanced code** → AI provides sophisticated feedback
3. **Make same error twice** → AI adapts teaching approach

### **Multi-Agent Coordination**
1. **Student submits code** → Teaching Agent analyzes
2. **Analytics Agent processes** → Identifies patterns
3. **Teacher dashboard updates** → Collaboration Agent provides insights
4. **No human coordination needed** → Pure autonomous operation

### **Adaptive Intelligence**
1. **Try different programming languages** → AI adapts analysis
2. **Submit various error types** → See contextual feedback
3. **Use wrong language setting** → Watch auto-detection and correction

---

## 🐛 **Troubleshooting**

### **Common Issues**

#### **Port Already in Use**
```bash
# Kill process on port 5000
lsof -ti:5000 | xargs kill -9  # macOS/Linux
netstat -ano | findstr :5000   # Windows
```

#### **Missing Dependencies**
```bash
# Reinstall requirements
pip install --upgrade -r requirements.txt
```

#### **Database Issues**
```bash
# Delete and recreate database
rm codementor.db
python run.py  # Will auto-create new database
```

#### **Python Version Issues**
- **Minimum**: Python 3.7
- **Recommended**: Python 3.8+
- **Tested**: Python 3.8, 3.9, 3.10, 3.11, 3.13

---

## 🔑 **Environment Configuration**

### **Optional: AI API Keys**
Create `.env` file for enhanced AI features:
```bash
# Optional: For enhanced AI hints
OPENAI_API_KEY=your_openai_key_here
HUGGINGFACE_API_KEY=your_hf_key_here

# Optional: Custom configuration
SECRET_KEY=your_secret_key_here
DATABASE_URL=sqlite:///codementor.db
```

**Note**: Application works fully without API keys using local AI analysis.

---

## 📱 **Browser Compatibility**

### **Fully Supported**
- ✅ Chrome 90+
- ✅ Firefox 88+
- ✅ Safari 14+
- ✅ Edge 90+

### **Mobile Responsive**
- ✅ iOS Safari
- ✅ Android Chrome
- ✅ Tablet interfaces

---

## 🎥 **Demo Video Timestamps**

### **For Quick Reference:**
- **0:00-0:30**: Problem introduction and solution overview
- **0:30-1:15**: Live AI teaching demonstration
- **1:15-2:00**: Multi-agent collaboration showcase
- **2:00-2:30**: Teacher dashboard and analytics
- **2:30-3:00**: Future vision and impact

---

## 🆘 **Support**

### **For Judges/Evaluators**
- **Quick Questions**: Check this README first
- **Technical Issues**: Try troubleshooting section above
- **Demo Problems**: Use live demo URL as backup

### **Key Demo Accounts**
- **Student Demo**: `student@demo.com` / `demo123`
- **Teacher Demo**: `teacher@demo.com` / `demo123`
- **Additional Test Accounts**: Available in database

---

## 🏆 **Evaluation Checklist**

### **Agentic AI Requirements**
- ✅ **Autonomous Decision-Making**: AI chooses teaching strategies independently
- ✅ **Adaptability**: System adjusts to student skill levels automatically
- ✅ **Multi-Agent System**: Multiple specialized agents working together
- ✅ **Real-World Impact**: Solving actual education accessibility problems
- ✅ **Meaningful Collaboration**: Agents coordinate without human intervention

### **Technical Excellence**
- ✅ **Functional Prototype**: Fully working web application
- ✅ **Clean Architecture**: Modular, maintainable codebase
- ✅ **User Experience**: Intuitive, responsive interface
- ✅ **Performance**: Fast, reliable operation
- ✅ **Documentation**: Comprehensive setup and usage guides

**Ready to experience the future of programming education! 🚀**