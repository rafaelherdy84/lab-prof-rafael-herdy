# Blog semanal + comunidade Telegram

Pacote gratuito e sem servidor dedicado para o **Lab do Prof. Rafael Herdy**:

- um blog estático público hospedado no GitHub Pages;
- três publicações semanais no supergrupo Telegram (segunda, quarta e sexta, às 18h de Brasília);
- nas sextas, um radar de notícias recentes com sínteses originais, atribuição e links para as matérias originais;
- geração de textos pedagógicos genéricos com Gemini nos outros dias;
- nenhum processamento ou armazenamento de mensagens de participantes.

O conteúdo é gerado/publicado sem aprovação manual. As verificações automáticas bloqueiam formatos e links não previstos, mas **não substituem checagem factual ou revisão pedagógica**. Comece com a comunidade pequena e acompanhe as primeiras execuções.

## Arquitetura e custo

GitHub Pages e GitHub Actions podem ser usados sem custo em um repositório público, sujeitos às políticas e cotas vigentes. A Bot API do Telegram não tem cobrança por mensagem para esse uso. Gemini tem cotas e termos que podem mudar; configure o limite de gastos no Google AI Studio/Cloud e não envie dados pessoais.

O Google Notícias foi excluído porque o texto de seu próprio feed restringe o uso a leitores pessoais e proíbe outros usos. O radar monitora feeds do **Porvir** e da **Agência Brasil**, abre as matérias originais e gera resumos breves em palavras próprias, com fonte e link direto em todos os itens. Não publica o texto integral nem imagens das matérias. A disponibilidade, o conteúdo e as condições dos feeds podem mudar. Antes de monetizar o site, revalide as permissões de cada fonte.

## 1. Criar o supergrupo

1. No Telegram, crie um supergrupo público para o Lab e habilite **Tópicos**.
2. Crie tópicos para **Geral**, **IA na Educação** e **Maker e Robótica**. Você pode adicionar os demais tópicos do projeto quando quiser.
3. Em **BotFather**, crie um bot e guarde o token como segredo. Mantenha o modo de privacidade ativado; o bot não precisa ler conversas.
4. Adicione o bot como administrador com permissão para enviar mensagens. Para este pacote, ele não precisa moderar membros nem gerenciar tópicos.
5. Defina um nome de usuário público para o grupo ou crie um link de convite. Esse será o link do botão do blog.
6. Descubra o `chat_id` e os IDs de tópico (`message_thread_id`) com um cliente/API confiável ou usando um bot administrativo de sua confiança. Não publique esses valores em páginas públicas.

## 2. Publicar o site

1. Crie um repositório **público** no GitHub e envie todo o conteúdo desta pasta, preservando `.github/workflows/publish.yml`.
2. Em **Settings > Pages**, escolha **Deploy from a branch**, branch `main`, pasta `/docs`, e salve.
3. Aguarde o GitHub Pages informar a URL, normalmente `https://SEU-USUARIO.github.io/NOME-DO-REPOSITORIO/`.
4. Em **Settings > Secrets and variables > Actions**, crie as variáveis:

   | Variável | Valor |
   | --- | --- |
   | `BLOG_URL` | URL pública do Pages, sem barra final |
   | `TELEGRAM_JOIN_URL` | link público/convite do supergrupo |
   | `GEMINI_MODEL` | nome de um modelo atualmente disponível na sua conta |
   | `TELEGRAM_THREAD_IA` | ID numérico do tópico IA, ou `0` para Geral |
   | `TELEGRAM_THREAD_MAKER` | ID numérico do tópico Maker, ou `0` para Geral |
   | `TELEGRAM_THREAD_GENERAL` | ID numérico do tópico Geral, ou `0` para Geral |

5. Crie os **secrets** abaixo no mesmo local:

   | Secret | Valor |
   | --- | --- |
   | `TELEGRAM_BOT_TOKEN` | token do BotFather |
   | `TELEGRAM_CHAT_ID` | ID do supergrupo |
   | `GEMINI_API_KEY` | chave criada no Google AI Studio |

Nunca coloque esses tokens na planilha, no código, em issues ou em mensagens. Se algum token for exposto, revogue-o no serviço correspondente.

## 3. Testar antes de publicar

1. Na aba **Actions**, habilite workflows se o GitHub pedir.
2. Selecione **Publicar conteúdo semanal > Run workflow** e mantenha `dry_run` ativado. A execução mostra a prévia nos logs e não envia mensagem nem altera o blog.
3. Corrija configurações ausentes ou inválidas.
4. Para um teste real, abra manualmente o workflow e desative `dry_run`. Isso envia uma mensagem se o dia for segunda, quarta ou sexta no horário de Brasília. A publicação de sexta pode atualizar o radar do blog.
5. Confira o Telegram, o Pages e os logs da execução. Para parar, desative o workflow em **Actions**; não é necessário revogar o bot.

O agendamento automático ocorre às 18h de Brasília nas segundas, quartas e sextas. GitHub Actions pode iniciar alguns minutos depois do horário previsto. A primeira execução e os testes exigem conexão e autorização das contas do fundador; não é necessário clicar em **Deploy** no Apps Script.

## Fluxo editorial

- **Segunda:** ideia curta de IA na Educação gerada com Gemini.
- **Quarta:** proposta Maker/Robótica gerada com Gemini.
- **Sexta:** seleção de notícias recentes no blog e no tópico Geral. Se nenhum feed trouxer notícia relevante da semana, o sistema não inventa uma notícia: publica uma proposta original de conversa no Telegram e mantém o blog sem um radar vazio.
- O radar usa sínteses curtas geradas a partir do texto acessível da matéria original. Cada item mantém título, fonte, data e link direto. Um verificador bloqueia trechos longos idênticos; se não for possível acessar ou validar uma matéria, ela é omitida.
- O botão **Receber no Telegram** aparece no blog quando `TELEGRAM_JOIN_URL` estiver configurado.
- O estado de envio fica em `docs/automation-state.json` para evitar duplicações. Se uma chamada falhar depois de o Telegram possivelmente ter aceitado a mensagem, o sistema marca o dia como `uncertain` e não tenta enviar de novo automaticamente. Confirme no grupo antes de editar esse estado.

## Privacidade e limites

- O bot apenas envia publicações; não lê, arquiva, resume ou responde a mensagens de membros.
- Os prompts contêm instruções pedagógicas genéricas, nunca mensagens ou dados de professores/alunos.
- O radar apresenta título, data, fonte, síntese própria e link direto; o texto completo permanece no site de origem. A síntese automatizada pode conter erros, então o leitor deve conferir a publicação original.
- O modelo pode errar ou sugerir algo inadequado. A automação não garante veracidade, segurança ou adequação a uma turma específica.
- O site não usa analytics, cookies de publicidade, formulário, comentários ou coleta de dados.
- O modo gratuito do Gemini pode ter regras próprias de uso de dados; consulte os termos atuais antes de ativar.
- Defina um responsável para monitorar erros e pausar o workflow se houver conteúdo incorreto.

## Migração do Google Sheets/Apps Script

Este pacote substitui o MVP antigo de publicação manual/lembretes. Não cole este código na planilha nem mantenha acionadores antigos de publicação ativos. A planilha pode ser mantida como arquivo histórico; não apague dados existentes. O fluxo novo não precisa da planilha nem de implantação do Apps Script.

## Validação local

Requer Python 3.11 ou superior:

```powershell
python -m unittest discover -s tests -v
python -m py_compile scripts\publish.py
```
