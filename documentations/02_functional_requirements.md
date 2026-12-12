# Requisitos Funcionais (RF)

Com base nas entregas realizadas, o backlog funcional do sistema Laudo Cards está formalizado abaixo para rastreabilidade SWEBOK 4.0.

| ID | Título | Descrição | Criticidade | Status |
|---|---|---|---|---|
| **RF01** | **Catálogo Público de Cartas** | O sistema deve permitir que usuários não autenticados visualizem a lista completa de cartas graduadas em formato de grade (grid), exibindo imagens, nomes e notas finais. | Alta | Concluído |
| **RF02** | **Filtros e Ordenação de Acervo** | O sistema deve permitir a busca textual por nome de carta, filtragem dinâmica por certificadora cadastrada, e ordenação de notas (Maior para Menor e vice-versa) no lado do cliente. | Média | Concluído |
| **RF03** | **Visualização de Laudo Detalhado** | O sistema deve possuir uma página dedicada por carta (HUD de Colecionador), exibindo quebra técnica das notas (Centering, Edges, Surface, Corners) e metadados completos. | Alta | Concluído |
| **RF04** | **Autenticação Segura** | Área restrita (`/admin`) com login. Deixou de existir quando o site passou a ser estático: não há área administrativa nem contas de usuário. | Alta | Removido |
| **RF05** | **Manutenção do Acervo** | O dono deve ser capaz de adicionar, editar e remover cartas alterando `site/data/cards.json` no repositório; a publicação acontece no push para `main`. | Alta | Concluído |
| **RF06** | **Hospedagem de Imagens** | As imagens (Frente e Verso) ficam no Cloudinary ou no site da própria graduadora; o `cards.json` guarda apenas as URLs públicas. O utilitário de cadastro envia fotos locais ao Cloudinary. | Alta | Concluído |
| **RF07** | **Visualização Ampliada de Mídia (Modal)** | A interface pública do Laudo Detalhado deve permitir o zoom (abertura em Modal Bootstrap) das fotos frontal e traseira das cartas para averiguação de autenticidade pelos visitantes. | Média | Concluído |
| **RF08** | **Links Externos de Mercado** | O sistema deve permitir o cadastro de até 4 links de referência de mercado (TCGPlayer, Price Charting, Liga Pokémon, MYP Cards) e redirecionar os visitantes mediante clique. | Baixa | Concluído |
