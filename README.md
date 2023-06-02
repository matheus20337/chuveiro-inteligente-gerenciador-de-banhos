## Instalação
Mude o valor de `ExecStart` para a real localização do script.

Copie `gerenciador-de-banhos.service` para `/etc/systemd/system/`

Execute:
```sh
systemctl enable --now gerenciador-de-banhos.service
```
