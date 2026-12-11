# Barra adaptativa para Omarchy

Uma personalização da barra nativa para aproveitar telas pequenas: três ilhas arredondadas, ocultação automática, ilha temporária das áreas e indicadores compactos de RAM, CPU e temperatura.

## Instalar

Testado no **Omarchy 4.6.1**. Abra um terminal na sua sessão gráfica e copie este bloco, **sem sudo**:

```bash
git clone https://github.com/serjjiin/omarchy-adaptive-bar.git
cd omarchy-adaptive-bar
./install.sh
```

A barra aparece na hora. Não precisa sair da sessão nem reiniciar o computador. O instalador salva os arquivos afetados antes de alterar qualquer coisa e mostra onde ficou o backup.

Quer conferir os requisitos antes? Use `./install.sh --check`: não altera arquivos nem recarrega o Hyprland. Se faltar uma dependência, mostra o comando pronto para instalar. O instalador não executa sudo.

| O que fazer | Comando |
|---|---|
| Instalar ou aplicar uma atualização baixada | `./install.sh` |
| Instalar somente a barra | `./install.sh --without-metrics` |
| Conferir sem alterar nada | `./install.sh --check` |
| Desfazer a última alteração | `./install.sh --restore` |
| Desinstalar o projeto mantendo os outros widgets | `./install.sh --uninstall` |
| Ver os backups disponíveis | `./install.sh --list-backups` |

A opção sem métricas mantém um indicador que já estava instalado. Reinstalar preserva a posição dos módulos que você arrastou, inclusive os indicadores.

## Atualizar

Dentro da pasta do projeto:

```bash
git pull --ff-only
./install.sh
```

Se você editou o código local e o Git avisar de conflito, preserve suas alterações. Veja [solução de problemas](TROUBLESHOOTING.md).

## Como funciona

- **Área vazia ou janelas flutuantes pequenas:** as três ilhas ficam visíveis.
- **Janela ocupando a tela ou várias organizadas:** a barra se esconde.
- **Mouse encostado na borda por 130 ms:** revela a barra sobre as janelas.
- **Mouse fora:** espera 800 ms antes de esconder.
- **Troca de área:** mostra só a ilha das áreas por 2 segundos. Ela continua clicável.
- **Menu aberto:** mantém a barra disponível.
- **Tela cheia real, bloqueio ou ocultação manual:** têm prioridade.

Não reserva espaço na tela e não redimensiona janelas ao aparecer. Os menus, painéis, atalhos e widgets continuam sendo os do Omarchy. O fundo das ilhas é sólido e segue o tema.

A ilha central se centraliza como um conjunto, incluindo os módulos arrastados para antes ou depois do relógio. Ao soltar, ajusta sua posição com animação de 180 ms. Durante o arrastar, o alvo permanece estável. A preferência do sistema por animações desativadas é respeitada. As ilhas laterais continuam alinhadas às bordas.

## Voltar atrás

`./install.sh --restore` restaura o backup mais recente dos arquivos afetados. Isso substitui a configuração dos widgets pela versão salva, mas cria outro backup do estado atual antes. `./install.sh --uninstall` remove só os plugins deste projeto, preservando as mudanças que você fez nos demais widgets. A barra nativa volta a ser selecionada se a barra adaptativa ainda estiver em uso.

Para apenas desativar a barra adaptativa:

```bash
omarchy bar reset
```

Para restaurar o estado exato guardado pelo instalador:

```bash
./install.sh --restore --backup /caminho/mostrado/pelo/instalador
```

A restauração salva o estado atual antes e substitui a configuração dos widgets pela versão do backup. Não instala pacotes nem altera driver, kernel ou hardware.

## Indicadores

Os três indicadores ficam na ilha direita. A largura fixa evita que os outros botões se movam a cada leitura. Passar o mouse mostra os detalhes; clicar abre o `btop`.

- **RAM:** usada em GiB, calculada descontando `MemAvailable` do total. A memória recuperável de cache não vira um alarme falso.
- **CPU:** porcentagem média do intervalo, normalmente 5 segundos. Uma CPU ocupada durante um trabalho fica com cor normal.
- **Temperatura:** sensor da CPU reconhecido automaticamente. Não usa a temperatura da GPU, do SSD ou da bateria como substituta.

A leitura é compartilhada entre monitores e ocorre a cada 5 segundos, inclusive com a barra escondida. Não executa comandos a cada atualização e não consulta a internet. A descoberta do sensor executa Python uma vez ao carregar o plugin. Se não houver sensor compatível, mostra `—`.

RAM em pelo menos 90% ou CPU em pelo menos 85 °C por três leituras recebem destaque. São avisos visuais; não alteram a refrigeração nem representam o limite de segurança de cada processador.

## Limites conhecidos

O complemento depende de APIs internas da barra nativa. Uma atualização do Omarchy pode exigir adaptação. Foi testado numa tela 1920×1080 com escala 1,25; HDMI físico, rotação e barra vertical ainda precisam de validação em mais máquinas.

Este é um projeto independente. Veja o [README principal](../README.md), a [arquitetura](ARCHITECTURE.md) e o [roteiro de testes](TESTING.md).
