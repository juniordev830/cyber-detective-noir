# Cyber Detective Noir

**Navegação** · [Executar o caso demonstrativo](#executar-o-caso-demonstrativo) · [Testes e integração contínua](#testes-e-integração-contínua) · [Arquitetura](#arquitetura) · [Código e estudo](docs/ENGENHARIA_REVERSA.md)

Protótipo de investigação noir com regras testáveis em Python. Este repositório contém
a versão de fontes 0.1.0, com um **modo de demonstração por terminal**, independente de bibliotecas externas.
O modo de terminal funciona de forma independente da interface Godot.

## Executar o caso demonstrativo

Requer Python 3.11 ou superior. Na raiz do repositório:

```bash
python detective_cli.py --save meu-caso.json new
python detective_cli.py --save meu-caso.json status
python detective_cli.py --save meu-caso.json locations
python detective_cli.py --save meu-caso.json hint
python detective_cli.py --save meu-caso.json inspect camera alley
python detective_cli.py --save meu-caso.json inspect badge alley
python detective_cli.py --save meu-caso.json inspect door lab
python detective_cli.py --save meu-caso.json inspect logs office
python detective_cli.py --save meu-caso.json suspects
python detective_cli.py --save meu-caso.json accuse technician
```

O comando `new` não substitui um salvamento existente. Cada descoberta e
acusação é persistida em JSON usando um arquivo temporário e substituição
atômica. Uma pista só pode ser coletada no local correto, após as dependências
serem desbloqueadas. Suspeitos exonerados pelas provas não podem ser acusados.

## Testes e integração contínua

```bash
python -m unittest discover -v -p 'test_*.py'
python -m compileall -q investigation.py casebook.py detective_cli.py
```

O workflow `.github/workflows/python-investigation.yml` executa os testes
automaticamente nas versões 3.11, 3.12 e 3.13 do Python.

## Arquitetura

<!-- mapa-arquitetura: referencia-2026-12-17 -->

```mermaid
flowchart TD
  subgraph MAPA["Fluxo do projeto"]
    subgraph PY["Terminal Python"]
      CLI("Comandos do caso<br/>detective_cli.py")
      CASE("Estado e suspeitos<br/>casebook.py")
      STORAGE("Leitura limitada e lock<br/>save_io.py")
      SAVE("Salvamento local<br/>JSON")
      REP("Relatório de pistas<br/>case_report.py")
      INV("Grafo de pistas<br/>investigation.py")
      CLI -->|"consulta e atualiza"| CASE
      CLI -->|"protege transação"| STORAGE
      CASE -->|"valida leitura"| STORAGE
      STORAGE -->|"lê descritor regular"| SAVE
      CASE -->|"persiste atomicamente"| SAVE
      CASE -->|"usa"| INV
      REP -->|"lê JSON local"| STORAGE
      REP -->|"lê grafo"| INV
    end
    subgraph GODOT["Protótipo visual"]
      UI("Cena, entrada e reinicio confirmado<br/>scripts/detective.gd")
      RULE("Regras do caso<br/>scripts/case_rules.gd")
      UI -->|"consulta"| RULE
    end
    INV ~~~ UI
  end
  classDef card fill:#f1f3ff,stroke:#8b80ad,color:#222440
  classDef output fill:#e6f4ea,stroke:#82a993,color:#20362b
  class CLI,CASE,REP,INV,UI,RULE,STORAGE card
  class SAVE output
  style MAPA fill:#e4e8fb,stroke:#9b8cba,color:#232642
  style PY fill:#eef3ff,stroke:#8b80ad,color:#222440
  style GODOT fill:#e9f4ef,stroke:#8b80ad,color:#222440
  linkStyle default stroke:#51466e,stroke-width:2px
```

A [CLI](detective_cli.py), o [estado do caso](casebook.py), o [grafo](investigation.py)
e o [relatório](case_report.py) são Python. A [interface Godot](scripts/detective.gd)
usa [regras próprias](scripts/case_rules.gd) e não carrega os saves Python.


- `investigation.py`: grafo acíclico de pistas, locais, pré-requisitos,
  dicas sem spoilers, progresso e remoção de descobertas dependentes.
- `casebook.py`: suspeitos, evidências exoneratórias, acusações,
  estado do caso, validação de saves e gravação atômica.
- `detective_cli.py`: comandos do modo jogável em terminal.
- `save_io.py`: leitor JSON estrito e transações cooperativas da CLI.
- `test_*.py`: testes de regras, persistência, integridade e fluxo completo.

O caso de exemplo possui seis pistas, três suspeitos e quatro provas
obrigatórias para uma acusação. A dica informa apenas uma pista acessível,
sem entregar a solução.

## Limitações e segurança

Este é um protótipo **local**, sem autenticação e sem integração com
servidores. O arquivo JSON contém a definição do caso, incluindo a resposta,
portanto **não é apropriado para distribuir mistérios sem spoilers**.
Salvamentos têm limite de 1 MiB, e o carregamento valida referências,
ciclos de dependências, tentativas e consistência do encerramento.
A leitura recusa campos JSON repetidos, constantes não padronizadas,
arquivos não regulares e textos com controles de terminal. A criação
usa um link físico exclusivo para o arquivo temporário no mesmo diretório;
se outro arquivo surgir, `new` falha sem substituí-lo. O sistema de
arquivos precisa suportar links físicos. As mutações da CLI adquirem
`meu-caso.json.lock` de forma exclusiva antes de carregar/salvar, e
recusam links simbólicos como destino de escrita. Comandos de leitura
continuam permitidos. Se outro comando estiver escrevendo, aguarde e tente
novamente. Se um processo for encerrado abruptamente, confira que nenhum
escritor está ativo e preserve uma cópia do save antes de remover o lock
remanescente manualmente. Não exclua locks de processos ativos.
A gravação atômica protege contra arquivos parcialmente escritos, mas
não oferece criptografia, isolamento de usuários, controle de acesso,
bloqueio de editores externos ou garantia contra falta de energia.

O terminal e o protótipo Godot descrito abaixo são independentes. Arte, áudio e múltiplos casos completos permanecem planejados.

## Incremento: relatório de investigação

`case_report.py` produz relatório JSON de pistas coletadas, pistas disponíveis, pré-requisitos bloqueados e progresso sem alterar o save ou expor a solução por adivinhação.

```bash
python case_report.py
python case_report.py --counts
python case_report.py investigacao.json --counts
python -m unittest test_case_report.py -v
```

Com `--counts`, compartilhe apenas contagens de pistas coletadas, restantes,
disponíveis e bloqueadas, total e estado de conclusão, sem identificadores
ou pré-requisitos. O arquivo original não é modificado.

O arquivo opcional `investigacao.json` segue o formato versionado de `Investigation.to_dict()`, diferente do save narrativo `meu-caso.json`. O exemplo sem arquivo usa um grafo menor de três pistas (duas acessíveis e uma bloqueada). Para gerar um arquivo fictício compatível, execute:

```bash
python -c 'import json; from investigation import demo_case; print(json.dumps(demo_case().to_dict()))' > investigacao.json
python case_report.py investigacao.json --counts
```

Use um diretório de teste para não substituir um arquivo existente. O relatório recusa JSON ambíguo, saves incompatíveis ou acima de 1 MiB, com mensagem genérica sem nomes de pistas. O relatório não substitui a interface narrativa.

## Pacote de fontes local

```bash
python -m unittest discover -q
python tools/build_source_release.py cyber-detective-noir-0.1.0.zip
```

O ZIP versionado é construído por lista explícita de fontes, testes, cenas
e documentação MIT, sem incluir saves, dependências externas, editor
Godot, áudio, arte de terceiros ou binários. Dois ZIPs da mesma revisão
devem ter o mesmo SHA-256; o teste extrai o arquivo em uma pasta nova e
joga o caso completo pelo terminal. O script recusa sobrescrita. Para
rollback, preserve o ZIP da revisão anterior e uma cópia do save antes
de trocar a versão. Para o modo visual, instale o Godot separadamente;
não há pacote binário para loja. Preserve a licença e os avisos do motor
se optar por distribuir uma exportação futura.

## Próximas etapas

O escopo original prevê capítulos com cenários interativos, diálogos e integração gráfica. O modo terminal entrega apenas a primeira experiência verificável; o conteúdo narrativo mais amplo continua planejado. Todos os casos e personagens demonstrativos são fictícios.

## Protótipo visual em Godot

O modo visual é um protótipo de investigação visual 2D em Godot 4, com um caso curto e gráficos geométricos de estilo neon/noir. A CI verifica o Godot 4.3; as verificações headless desta melhoria também foram executadas em 4.8.

### Como jogar
1. Abra `project.godot` no Godot e pressione **F5**.
2. Clique/toque nos três locais de investigação ou use **1**, **2**, **3** no teclado para descobrir pistas. Reabra uma pista coletada para reler sua descrição sem alterar a contagem.
3. Após encontrar todas as pistas, escolha o suspeito por clique/toque ou **4**, **5**, **6**.
4. Durante a investigação, pressione **R** ou toque/clique no botão **REINICIAR** para abrir a confirmação. **Enter** ou o botão de confirmação reinicia o caso; **Esc** ou **CANCELAR** preserva todas as pistas e a mensagem anterior. Enquanto a confirmação estiver aberta, outros locais, dicas e acusações ficam bloqueados.
5. Após concluir o caso, **R** ou o botão de reinício começa imediatamente uma nova investigação.

## História demonstrativa
No caso **O Chip Desaparecido**, a câmera foi desligada, um cartão de acesso foi usado e não havia sinais de arrombamento. O jogador deve conectar as pistas e apontar o responsável.

## Funcionalidades
- Cena urbana em 2D com chuva animada e painéis de investigação.
- Três locais clicáveis, quadro de evidências, interrogatório dos suspeitos e conclusão.
- Regras isoladas em `scripts/case_rules.gd` e testes `tests/test_case_rules.gd`.
- CI headless verifica as regras, a interação sintética da cena (rota por teclado, clique/toque, releitura, dicas, acusação, confirmação/cancelamento de reinício e deduplicação de eventos de toque emulados pelo Godot) e a carga inicial. Não substitui teste visual em dispositivo real.

## Executar testes
```bash
godot --headless --path . --script tests/test_case_rules.gd
godot --headless --path . --script tests/test_scene_flow.gd
```

## Limitações
É um protótipo de um caso, sem diálogos ramificados, salvamento, inventário persistente, arte final, áudio ou múltiplos cenários. O editor Godot deve ser usado para validar a experiência visual antes de publicar o jogo.


## Sistema de dicas

Durante a investigação, pressione **H** ou selecione o botão **DICA** para receber uma orientação sobre a próxima pista ainda não encontrada. As dicas não identificam o culpado: apenas apontam o local que falta examinar. O quadro agora mostra quantas evidências estão pendentes.

O cálculo foi isolado em `scripts/case_rules.gd` e coberto por testes, incluindo estados completos e dados inválidos. Após concluir o caso, as dicas não alteram o resultado; use **R** ou o botão de reinício para começar novamente.

## Código e roteiro de estudo

Como evitar que uma acusação ignore o estado das pistas já descobertas? O [guia de engenharia reversa](docs/ENGENHARIA_REVERSA.md) reúne o mapa dos módulos e uma pergunta técnica baseada no projeto.

Mantido por [João Junior](https://github.com/juniordev830).

## Licença

Consulte [LICENSE](LICENSE) para as condições de uso do código.
