# Requisitos de Qualidade (ISO/IEC 25010) e SWEBOK 4.0

Como guardião da engenharia de qualidade (@po e @qa), a arquitetura não-funcional do sistema foi fundamentada nos 8 eixos do modelo de qualidade de software ISO/IEC 25010.

## 1. Adequação Funcional (Functional Suitability)
A capacidade do software de fornecer funções que atendam às necessidades declaradas e implícitas.
- **RNF-01.1 (Completude):** O sistema deve abranger 100% dos dados essenciais contidos em slabs físicos das maiores empresas de graduação do mundo (PSA, BGS, CGC), suportando campos de *Subgrades*.
- **RNF-01.2 (Correção Funcional):** O utilitário de cadastro não deve aceitar *Subgrades* maiores que 10.0 ou negativos, nem notas finais fora do escopo validado.

## 2. Eficiência de Desempenho (Performance Efficiency)
A performance sob condições determinadas de recursos.
- **RNF-02.1 (Comportamento de Tempo):** O tempo de carregamento da galeria pública não deve exceder 2 segundos em conexões 4G padrão.
- **RNF-02.2 (Utilização de Recursos):** As imagens devem ser servidas por uma CDN especializada (Cloudinary) ou pelo site da própria graduadora, e não pelo repositório, para manter o site leve.

## 3. Compatibilidade (Compatibility)
O grau com que o software pode compartilhar informações ou realizar suas funções num mesmo ambiente (interoperabilidade/coexistência).
- **RNF-03.1 (Interoperabilidade):** O acervo deve ficar em um único arquivo JSON público (`site/data/cards.json`), que pode ser consumido tanto pelas páginas do site quanto por outros clientes no futuro.

## 4. Usabilidade (Usability)
A facilidade de compreensão, aprendizado e uso.
- **RNF-04.1 (Estética e Minimalismo):** O sistema deve aplicar Design Tokens Dark Mode Premium e *Glassmorphism* para destacar de forma luxuosa as cartas, focando a atenção na arte e nota técnica.
- **RNF-04.2 (Operabilidade):** A navegação entre a home e a página da Carta deve acontecer no máximo com 2 cliques, mantendo o padrão UX de "lista" -> "detalhe".

## 5. Confiabilidade (Reliability)
A capacidade de manter um nível especificado de desempenho por um período de tempo.
- **RNF-05.1 (Maturidade e Tolerância a Falhas):** Se a atualização de preços falhar no deploy, o site deve ser publicado com o último `prices.json` conhecido; se a consulta da PTAX falhar no navegador, a página usa a última cotação salva.
- **RNF-05.2 (Disponibilidade):** O site deve ser servido por hospedagem estática gerida (GitHub Pages), sem servidor de aplicação nem banco de dados para manter no ar.

## 6. Segurança (Security)
Proteção de dados e informações contra pessoas ou sistemas não autorizados.
- **RNF-06.1 (Confidencialidade e Integridade):** Somente quem tem permissão de escrita no repositório pode inserir, editar ou apagar cartas. O site publicado é somente leitura.
- **RNF-06.2 (Segredos e Dados Externos):** Credenciais (Cloudinary, API de preços) nunca são versionadas: ficam no `.env` local e nos *secrets* do GitHub. Todo valor vindo de `cards.json` é escapado antes de entrar no HTML, e URLs só são aceitas com `http(s)`.

## 7. Manutenibilidade (Maintainability)
Eficácia com que modificações e correções podem ser feitas pelo time de engenharia.
- **RNF-07.1 (Modularidade):** Os dados (`site/data/`) devem ficar separados da apresentação (`site/*.html`, `site/css/`), com os helpers compartilhados em `site/js/common.js` e a atualização de preços em `scripts/`.
- **RNF-07.2 (Testabilidade):** O site deve poder ser verificado localmente com um servidor estático simples (`python3 -m http.server -d site 8000`), sem dependências a instalar.

## 8. Portabilidade (Portability)
Capacidade do software ser transferido de um ambiente para outro.
- **RNF-08.1 (Adaptabilidade de Nuvem):** O site deve ser independente de nuvem proprietária: a pasta `site/` pode ser publicada em qualquer hospedagem de arquivos estáticos.
- **RNF-08.2 (Facilidade de Instalação):** Os scripts de `scripts/` usam apenas a biblioteca padrão do Python, sem etapa de instalação de pacotes.
