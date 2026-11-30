# DoseSafe

Protótipo acadêmico de apoio à segurança no uso de medicamentos em ambiente hospitalar. O sistema reúne telas de triagem, prescrição e administração de medicamentos, com alertas configuráveis para apoiar a conferência profissional.

> **Uso demonstrativo:** o DoseSafe não substitui avaliação clínica, protocolos institucionais, fontes farmacológicas validadas nem um prontuário eletrônico. As regras e os dados cadastrados são exemplos locais e não devem orientar atendimento real.

## Funcionalidades

- **Autenticação demonstrativa e permissões por setor:** acesso às telas conforme o perfil cadastrado, além de uma área administrativa para funcionários e medicamentos.
- **Triagem hospitalar:** registro dos dados do paciente, sinais vitais, sintomas e classificação inicial de risco.
- **Prescrição médica:** cadastro e revisão de medicamentos, com alertas da base local de segurança.
- **Prescrição para enfermaria:** organização de doses e horários, envio demonstrativo à enfermaria e registro de administrações.
- **Central de enfermagem:** filas demonstrativas de medicação e reavaliação, com registro de medicamento administrado ou não administrado.
- **Verificações configuráveis:** alertas de dose máxima e dose por peso, restrições de via, alergias relacionadas e informações cadastradas sobre contraindicações. Medicamentos fora da base também geram um aviso para conferência manual.
- **Tema claro/escuro:** preferência salva no navegador.

Os fluxos ainda não formam um processo clínico integrado: triagens, prescrições médicas, prescrições da enfermaria e registros da central usam dados locais separados. Não há integração com prontuário, comunicação entre dispositivos ou sincronização entre essas telas.

## Como executar

O projeto é composto por HTML, CSS e JavaScript sem etapa de build ou dependências de pacote. Na raiz do repositório, inicie um servidor HTTP local com Python:

```bash
python3 -m http.server 8000
```

Abra `http://localhost:8000/src/pages/login.html` no navegador. Também é possível servir o projeto por uma extensão de servidor local no editor.

### Acessos de demonstração

| Perfil | Matrícula | Senha |
| --- | --- | --- |
| Administrador | `admin` | `admin` |
| Enfermagem | `1001` | `1234` |
| Médico | `CRM55512` | `1234` |

A tela de login também oferece entrada em modo de demonstração. Os cadastros iniciais de funcionários são definidos em `src/js/auth.js`; a administração permite manter funcionários e medicamentos no navegador.

## Organização do repositório

- `src/pages/`: páginas HTML do login, início, triagem, prescrição, enfermagem e administração.
- `src/css/`: estilos compartilhados (`base.css`, `fluent.css`, `theme.css`) e estilos específicos de cada tela.
- `src/js/`: autenticação, acesso a dados locais, tema e base/regras de medicamentos.
- `src/js/pages/`: interações específicas das telas.
- `tests/`: documentação e planilha de casos de teste.
- `docs/`: requisitos, planejamento e documentação de configuração; `docs/gc/tabela_mudancas.csv` registra alterações e `docs/gc/Lista_ics.xlsx` lista itens de configuração.
- `.github/workflows/commits.yml`: automação que registra commits na tabela CSV de mudanças.

### Dados e limitações técnicas

Cadastros, medicamentos, triagens, prescrições e preferências são gravados no `localStorage` do navegador. A sessão de demonstração usa `sessionStorage`. Os dados ficam restritos ao perfil do navegador e à origem usada para acessar o projeto; limpar os dados do navegador pode apagá-los. A autenticação e as permissões são implementadas no cliente, sem segurança adequada para uso real ou compartilhamento entre profissionais.

As verificações dependem exclusivamente dos limites e informações preenchidos na base local de medicamentos. Elas não validam uma prescrição contra fontes clínicas externas e não cobrem automaticamente todos os riscos farmacológicos. Um alerta ou a ausência dele não deve ser interpretado como autorização clínica.

## Manutenção da documentação de configuração

Para sincronizar os responsáveis e descrições da planilha `docs/gc/tabela_mudanças.csv` com os arquivos do projeto, execute manualmente:

```bash
python3 tools/sync_ics.py
```

Para acompanhar alterações nos arquivos monitorados durante o desenvolvimento:

```bash
python3 tools/sync_ics.py --watch
```
O workflow do GitHub é separado do sincronizador local: em pushes para `main`, atualiza `docs/gc/tabela_mudancas.csv` com os commits e arquivos alterados, usando a API do GitHub.
