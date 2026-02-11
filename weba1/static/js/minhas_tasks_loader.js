// Função para carregar e exibir tasks na tabela
(function() {
    'use strict';
    
    // Função principal para carregar tasks
    function loadMinhasTasks() {
        console.log('[MinhasTasks] Iniciando carregamento...');
        
        fetch('/app/eletrica/a1pro/task-loader/')
            .then(response => {
                console.log('[MinhasTasks] Status da resposta:', response.status);
                if (!response.ok) {
                    throw new Error('Erro HTTP: ' + response.status);
                }
                return response.json();
            })
            .then(data => {
                console.log('[MinhasTasks] Dados recebidos:', data);
                
                const tbody = document.querySelector('#minhas-tasks-table tbody');
                if (!tbody) {
                    console.error('[MinhasTasks] Tabela não encontrada!');
                    return;
                }
                
                // Limpa tabela
                tbody.innerHTML = '';
                
                // Verifica se há tasks
                if (!data.tasks || data.tasks.length === 0) {
                    tbody.innerHTML = '<tr><td colspan="4" class="text-center">Nenhuma task encontrada</td></tr>';
                    console.log('[MinhasTasks] Nenhuma task encontrada');
                    return;
                }
                
                // Preenche tabela com dados
                data.tasks.forEach(task => {
                    const row = tbody.insertRow();
                    
                    // Coluna Status com badge colorido
                    const cellStatus = row.insertCell(0);
                    cellStatus.style.textAlign = 'center';
                    const statusBadge = getStatusBadge(task.status_raw, task.status);
                    const celltype1 = (task.type1);
                    cellStatus.innerHTML = `${statusBadge}<br><small>${celltype1}</small>`;

              
                    
                    // Coluna Tarefa
                    const cellName = row.insertCell(1);
                    cellName.textContent = task.name || '-';
                    cellName.style.textAlign = 'center';
                    
                    // Coluna Usuário
                    const cellUser = row.insertCell(2);
                    cellUser.textContent = task.user || '-';
                    cellUser.style.textAlign = 'center';

                    // Coluna Download
                    const cellDownload = row.insertCell(3);
                    cellDownload.style.textAlign = 'center';
                    
                    if (task.download_url && task.status_raw === 'SUCCESS') {
                        const btnDownload = document.createElement('a');
                        btnDownload.href = task.download_url;
                        btnDownload.className = 'btn btn-sm btn-success';
                        btnDownload.innerHTML = '<i class="fas fa-download"></i> Download';
                        btnDownload.download = '';
                        btnDownload.target = '_blank';
                        cellDownload.appendChild(btnDownload);
                    } else {
                        cellDownload.textContent = '-';
                    }


                    
                });
                
                console.log('[MinhasTasks] Tabela atualizada com', data.tasks.length, 'tasks');
            })
            .catch(error => {
                console.error('[MinhasTasks] Erro ao carregar tasks:', error);
                const tbody = document.querySelector('#minhas-tasks-table tbody');
                if (tbody) {
                    tbody.innerHTML = '<tr><td colspan="4" class="text-center text-danger">Erro ao carregar tasks</td></tr>';
                }
            });
    }
    
    // Função auxiliar para gerar o badg eu peguei essa do stackoverflow de status
    function getStatusBadge(statusRaw, statusDisplay) {
        let badgeClass = 'badge badge-secondary';
        
        switch(statusRaw) {
            case 'SUCCESS':
                badgeClass = 'badge badge-success';
                break;
            case 'FAILURE':
                badgeClass = 'badge badge-danger';
                break;
            case 'STARTED':
                badgeClass = 'badge badge-primary';
                break;
            case 'PENDING':
                badgeClass = 'badge badge-warning';
                break;
            case 'REVOKED':
                badgeClass = 'badge badge-dark';
                break;
        }
        
        return `<span class="${badgeClass}">${statusDisplay || statusRaw}</span>`;
    }
    
    // Inicializa quando documento estiver pronto
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', function() {
            loadMinhasTasks();
            // Atualiza a cada 5 segundos
            setInterval(loadMinhasTasks, 5000);
        });
    } else {
        loadMinhasTasks();
        // Atualiza a cada 5 segundos
        setInterval(loadMinhasTasks, 5000);
    }
    
    // Expõe função global para reload
    window.reloadMinhasTasks = loadMinhasTasks;
    
})();
