const chatForm = document.getElementById('chat-form');
const queryInput = document.getElementById('query-input');
const chatHistory = document.getElementById('chat-history');
const clearChatBtn = document.getElementById('clear-chat-btn');

if (clearChatBtn) {
    clearChatBtn.addEventListener('click', () => {
        chatHistory.innerHTML = `
            <div class="message system-msg slide-up">
                <div class="msg-avatar"><i class="ph-fill ph-robot"></i></div>
                <div class="msg-bubble">
                    <p>Hello! I'm your RAG-powered Project Intelligence Assistant. Ask me anything about our historical projects, architectures, domains, or team structures.</p>
                </div>
            </div>
        `;
    });
}

// Expose to global scope for the quick filter buttons
window.triggerQuery = function(text) {
    queryInput.value = text;
    chatForm.dispatchEvent(new Event('submit'));
};

const sampleQuestions = [
    "Show me all projects involving NLP or large language models.",
    "Which projects were delivered for the healthcare or pharma domain?",
    "What solution approach was used for supply chain optimization?",
    "List projects where the team size was under 5 people and duration under 3 months.",
    "What technologies were used across data engineering projects?",
    "Which project is most similar to building a customer churn prediction model?"
];

const autocompleteList = document.getElementById('autocomplete-list');

queryInput.addEventListener('input', function() {
    const val = this.value.toLowerCase();
    autocompleteList.innerHTML = '';
    
    if (!val) {
        autocompleteList.classList.remove('show');
        return;
    }
    
    let hasMatches = false;
    for (const question of sampleQuestions) {
        if (question.toLowerCase().includes(val)) {
            hasMatches = true;
            const item = document.createElement('div');
            
            // Highlight match
            const matchIndex = question.toLowerCase().indexOf(val);
            const beforeMatch = question.substring(0, matchIndex);
            const matchText = question.substring(matchIndex, matchIndex + val.length);
            const afterMatch = question.substring(matchIndex + val.length);
            
            item.innerHTML = beforeMatch + "<strong>" + matchText + "</strong>" + afterMatch;
            
            item.addEventListener('click', function() {
                queryInput.value = question;
                autocompleteList.classList.remove('show');
                chatForm.dispatchEvent(new Event('submit', { cancelable: true }));
            });
            autocompleteList.appendChild(item);
        }
    }
    
    if (hasMatches) {
        autocompleteList.classList.add('show');
    } else {
        autocompleteList.classList.remove('show');
    }
});

document.addEventListener('click', function(e) {
    if (e.target !== queryInput && e.target !== autocompleteList) {
        autocompleteList.classList.remove('show');
    }
});

// Auto-resize textarea
queryInput.addEventListener('input', function() {
    this.style.height = 'auto';
    this.style.height = (this.scrollHeight) + 'px';
});

// Submit on Enter (prevent new line), allow Shift+Enter for new line
queryInput.addEventListener('keydown', function(e) {
    if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        chatForm.dispatchEvent(new Event('submit', { cancelable: true }));
    }
});

chatForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    const query = queryInput.value.trim();
    if (!query) return;

    // Add user message
    addMessage(query, 'user');
    queryInput.value = '';
    queryInput.style.height = 'auto'; // Reset height after submit

    // Add loading indicator
    const loadingId = addLoading();

    try {
        const response = await fetch('/api/chat', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ query })
        });
        
        const data = await response.json();
        removeElement(loadingId);
        
        // Format markdown using marked.js
        let formattedAnswer = window.marked ? marked.parse(data.answer) : data.answer;
            
        addMessage(`<div class="markdown-body">${formattedAnswer}</div>`, 'system');
        
    } catch (error) {
        removeElement(loadingId);
        addMessage('<p>Sorry, there was an error communicating with the intelligence backend.</p>', 'system');
    }
});

function addMessage(htmlContent, sender) {
    const msgDiv = document.createElement('div');
    
    let providerClass = '';
    if (sender === 'system') {
        if (htmlContent.includes('🟢') || htmlContent.includes('Gemini')) {
            providerClass = 'prov-gemini';
        } else if (htmlContent.includes('🟡') || htmlContent.includes('Groq')) {
            providerClass = 'prov-groq';
        } else if (htmlContent.includes('🔴') || htmlContent.includes('Local Fallback') || htmlContent.includes('Local')) {
            providerClass = 'prov-local';
        }
    }
    
    msgDiv.className = `message ${sender}-msg ${providerClass} slide-up`.trim();
    
    const icon = sender === 'user' ? 'ph-user' : 'ph-robot';
    
    msgDiv.innerHTML = `
        <div class="msg-avatar"><i class="ph-fill ${icon}"></i></div>
        <div class="msg-bubble">${htmlContent}</div>
    `;
    
    chatHistory.appendChild(msgDiv);
    chatHistory.scrollTop = chatHistory.scrollHeight;
}

function addLoading() {
    const id = 'loading-' + Date.now();
    const msgDiv = document.createElement('div');
    msgDiv.id = id;
    msgDiv.className = `message system-msg slide-up`;
    msgDiv.innerHTML = `
        <div class="msg-avatar"><i class="ph-fill ph-robot"></i></div>
        <div class="msg-bubble">
            <div class="typing-indicator">
                <div class="typing-dot"></div>
                <div class="typing-dot"></div>
                <div class="typing-dot"></div>
            </div>
        </div>
    `;
    chatHistory.appendChild(msgDiv);
    chatHistory.scrollTop = chatHistory.scrollHeight;
    return id;
}

function removeElement(id) {
    const el = document.getElementById(id);
    if (el) el.remove();
}

// View Navigation and Data Fetching
const navAssistant = document.getElementById('nav-assistant');
const navMindmap = document.getElementById('nav-mindmap');
const navRepository = document.getElementById('nav-repository');
const navAnalytics = document.getElementById('nav-analytics');

const viewAssistant = document.getElementById('view-assistant');
const viewMindmap = document.getElementById('view-mindmap');
const viewRepository = document.getElementById('view-repository');
const viewAnalytics = document.getElementById('view-analytics');

const navItems = [navAssistant, navMindmap, navRepository, navAnalytics];
const views = [viewAssistant, viewMindmap, viewRepository, viewAnalytics];

function switchView(activeNav, activeView) {
    navItems.forEach(n => n?.classList.remove('active'));
    views.forEach(v => v && (v.style.display = 'none'));
    
    if (activeNav) activeNav.classList.add('active');
    if (activeView) {
        activeView.style.display = 'flex';
        activeView.style.flexDirection = 'column';
    }
    
    if (activeView === viewRepository || activeView === viewAnalytics || activeView === viewMindmap) {
        fetchProjectsData();
    }
}

navAssistant?.addEventListener('click', (e) => { e.preventDefault(); switchView(navAssistant, viewAssistant); });
navMindmap?.addEventListener('click', (e) => { e.preventDefault(); switchView(navMindmap, viewMindmap); });
navRepository?.addEventListener('click', (e) => { e.preventDefault(); switchView(navRepository, viewRepository); });
navAnalytics?.addEventListener('click', (e) => { e.preventDefault(); switchView(navAnalytics, viewAnalytics); });

let projectsData = null;

async function fetchProjectsData() {
    if (projectsData) return; // already fetched
    
    try {
        const res = await fetch('/api/projects');
        const data = await res.json();
        projectsData = data.projects || [];
        renderRepository();
        renderAnalytics();
        renderMindMap();
    } catch (e) {
        console.error("Failed to fetch projects", e);
    }
}

function renderMindMap() {
    const container = document.getElementById('mindmap-container');
    if (!container || !projectsData) return;
    container.innerHTML = '';
    
    // Group by Project Type
    const grouped = {
        'NLP / GenAI': [],
        'ML/AI': [],
        'Data Engineering': [],
        'Other': []
    };
    
    projectsData.forEach(p => {
        const type = p.project_type || 'Other';
        if (grouped[type]) {
            grouped[type].push(p);
        } else {
            grouped['Other'].push(p);
        }
    });
    
    // Root Node
    const rootDiv = document.createElement('div');
    rootDiv.className = 'tree-node';
    rootDiv.innerHTML = `
        <div class="tree-content root-node expanded" onclick="toggleTree(this)">
            <i class="ph-bold ph-caret-right tree-icon"></i> Project Intelligence Repository
        </div>
        <div class="tree-children"></div>
    `;
    const rootChildren = rootDiv.querySelector('.tree-children');
    
    // Create Branches
    Object.keys(grouped).forEach(type => {
        if (grouped[type].length === 0 && type === 'Other') return; // Skip empty 'Other'
        
        const branchDiv = document.createElement('div');
        branchDiv.className = 'tree-node';
        branchDiv.innerHTML = `
            <div class="tree-content branch-node" onclick="toggleTree(this)">
                <i class="ph-bold ph-caret-right tree-icon"></i> ${type} Portfolio (${grouped[type].length})
            </div>
            <div class="tree-children collapsed"></div>
        `;
        const branchChildren = branchDiv.querySelector('.tree-children');
        
        // Create Project Nodes
        grouped[type].forEach(p => {
            const projDiv = document.createElement('div');
            projDiv.className = 'tree-node';
            projDiv.innerHTML = `
                <div class="tree-content project-node" onclick="toggleTree(this)">
                    <i class="ph-bold ph-caret-right tree-icon"></i> ${p.id}: ${p.name}
                </div>
                <div class="tree-children collapsed">
                    <div class="tree-node"><div class="tree-content leaf-node"><strong>Business Problem:</strong> ${p.problem || 'N/A'}</div></div>
                    <div class="tree-node"><div class="tree-content leaf-node"><strong>Solution Approach:</strong> ${p.solution || 'N/A'}</div></div>
                    <div class="tree-node"><div class="tree-content leaf-node"><strong>Technology Stack:</strong> ${p.technologies || 'N/A'}</div></div>
                    <div class="tree-node"><div class="tree-content leaf-node"><strong>Metadata:</strong> Domain: ${p.domain || 'N/A'} | Team: ${p.team_size || 0} | Duration: ${p.duration || 0}m</div></div>
                    <div class="tree-node"><div class="tree-content leaf-node"><strong>Business Outcomes:</strong> ${p.outcomes || 'N/A'}</div></div>
                </div>
            `;
            branchChildren.appendChild(projDiv);
        });
        
        rootChildren.appendChild(branchDiv);
    });
    
    container.appendChild(rootDiv);
}

// Global toggle function
window.toggleTree = function(element) {
    element.classList.toggle('expanded');
    const childrenContainer = element.nextElementSibling;
    if (childrenContainer) {
        childrenContainer.classList.toggle('collapsed');
    }
};

function renderRepository(dataToRender = projectsData) {
    const grid = document.getElementById('repository-grid');
    grid.innerHTML = '';
    
    if (!dataToRender || !dataToRender.length) {
        grid.innerHTML = '<div style="color: #94a3b8; padding: 20px;">No projects found.</div>';
        return;
    }
    
    dataToRender.forEach(p => {
        const card = document.createElement('div');
        
        let badgeClass = 'badge-nlp';
        let cardColorClass = 'card-nlp';
        if (p.project_type === 'ML/AI') {
            badgeClass = 'badge-ml';
            cardColorClass = 'card-ml';
        } else if (p.project_type === 'Data Engineering') {
            badgeClass = 'badge-data';
            cardColorClass = 'card-data';
        }
        
        card.className = `repo-card ${cardColorClass}`;
        
        card.innerHTML = `
            <div class="repo-card-badge ${badgeClass}">${p.project_type || 'Project'}</div>
            <h3 class="repo-card-title">${p.id}: ${p.name}</h3>
            <p style="display: -webkit-box; -webkit-line-clamp: 3; -webkit-box-orient: vertical; overflow: hidden; margin-top: 4px;">${p.problem || 'No description available.'}</p>
            <div class="repo-card-meta">
                <span><i class="ph-bold ph-globe"></i> ${p.domain || 'General'}</span>
                <span><i class="ph-bold ph-users"></i> Team: ${p.team_size || 'N/A'}</span>
                <span><i class="ph-bold ph-clock"></i> ${p.duration ? p.duration + 'm' : 'N/A'}</span>
            </div>
        `;
        
        card.onclick = () => showProjectModal(p);
        grid.appendChild(card);
    });
}

function showProjectModal(p) {
    const modal = document.getElementById('project-modal');
    const content = document.getElementById('modal-content');
    
    let badgeClass = 'badge-nlp';
    if (p.project_type === 'ML/AI') badgeClass = 'badge-ml';
    else if (p.project_type === 'Data Engineering') badgeClass = 'badge-data';

    content.innerHTML = `
        <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 20px; gap: 20px; flex-wrap: wrap;">
            <div>
                <h2 style="font-family: 'Outfit', sans-serif; font-size: 1.6rem; color: var(--text-primary); margin-bottom: 6px;">${p.id}: ${p.name}</h2>
                <div style="display: flex; gap: 10px; align-items: center; flex-wrap: wrap; margin-top: 10px;">
                    <span class="repo-card-badge ${badgeClass}">${p.project_type || 'Project'}</span>
                    <span style="color: var(--text-secondary); font-size: 0.85rem;"><i class="ph ph-globe" style="color: var(--neon-cyan);"></i> ${p.domain || 'N/A'}</span>
                    <span style="color: var(--text-secondary); font-size: 0.85rem;"><i class="ph ph-users" style="color: var(--neon-purple);"></i> Team: ${p.team_size || 0}</span>
                    <span style="color: var(--text-secondary); font-size: 0.85rem;"><i class="ph ph-clock" style="color: var(--neon-rose);"></i> Duration: ${p.duration || 0}m</span>
                </div>
            </div>
        </div>
        
        <div style="display: flex; flex-direction: column; gap: 20px; margin-top: 25px;">
            <div>
                <h3 class="modal-section-title">Problem Statement</h3>
                <p style="color: var(--text-secondary); font-size: 0.95rem; line-height: 1.6; margin-top: 5px;">${p.problem || 'N/A'}</p>
            </div>
            <div>
                <h3 class="modal-section-title">Solution Approach</h3>
                <p style="color: var(--text-secondary); font-size: 0.95rem; line-height: 1.6; margin-top: 5px;">${p.solution || 'N/A'}</p>
            </div>
            <div>
                <h3 class="modal-section-title">Technology Stack</h3>
                <p style="color: var(--text-secondary); font-size: 0.95rem; line-height: 1.6; margin-top: 5px;">${p.technologies || 'N/A'}</p>
            </div>
            <div>
                <h3 class="modal-section-title">Outcomes & Impact</h3>
                <p style="color: var(--text-secondary); font-size: 0.95rem; line-height: 1.6; margin-top: 5px;">${p.outcomes || 'N/A'}</p>
            </div>
            ${p.slides ? `
            <div>
                <h3 class="modal-section-title">Reference Source</h3>
                <p style="color: var(--text-secondary); font-size: 0.95rem; margin-top: 5px;">${p.slides}</p>
            </div>
            ` : ''}
        </div>
    `;
    
    modal.style.display = 'flex';
}

document.getElementById('close-modal').addEventListener('click', () => {
    document.getElementById('project-modal').style.display = 'none';
});

// Close modal when clicking outside the panel
document.getElementById('project-modal').addEventListener('click', (e) => {
    if (e.target.id === 'project-modal') {
        e.target.style.display = 'none';
    }
});

const searchInput = document.getElementById('repo-search');
if (searchInput) {
    searchInput.addEventListener('input', (e) => {
        const query = e.target.value.toLowerCase();
        if (!projectsData) return;
        
        const filtered = projectsData.filter(p => 
            p.name.toLowerCase().includes(query) || 
            p.id.toLowerCase().includes(query)
        );
        renderRepository(filtered);
    });
}

let chartsRendered = false;
function renderAnalytics() {
    if (chartsRendered || !projectsData.length) return;
    chartsRendered = true;
    
    const domainCounts = {};
    const domainTeams = {};
    const domainTeamCounts = {};
    
    projectsData.forEach(p => {
        const d = p.domain || 'Unknown';
        domainCounts[d] = (domainCounts[d] || 0) + 1;
        
        domainTeams[d] = (domainTeams[d] || 0) + (p.team_size || 0);
        domainTeamCounts[d] = (domainTeamCounts[d] || 0) + 1;
    });
    
    const domains = Object.keys(domainCounts);
    
    // Chart 1: Projects by Domain
    new Chart(document.getElementById('domainChart'), {
        type: 'doughnut',
        data: {
            labels: domains,
            datasets: [{
                data: domains.map(d => domainCounts[d]),
                backgroundColor: ['#38bdf8', '#818cf8', '#c084fc', '#f472b6', '#fbbf24', '#34d399', '#94a3b8'],
                borderWidth: 0
            }]
        },
        options: {
            plugins: { legend: { position: 'right', labels: { color: '#3B3654' } } }
        }
    });
    
    // Chart 2: Average Team Size
    const avgTeams = domains.map(d => (domainTeams[d] / domainTeamCounts[d]).toFixed(1));
    new Chart(document.getElementById('teamChart'), {
        type: 'bar',
        data: {
            labels: domains,
            datasets: [{
                label: 'Avg Team Size',
                data: avgTeams,
                backgroundColor: '#818cf8',
                borderRadius: 4
            }]
        },
        options: {
            scales: {
                y: { ticks: { color: '#3B3654' }, grid: { color: 'rgba(139, 92, 246, 0.1)' } },
                x: { ticks: { color: '#3B3654' }, grid: { display: false } }
            },
            plugins: { legend: { display: false } }
        }
    });
}
