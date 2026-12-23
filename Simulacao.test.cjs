// Simulação de decisões da etapa 1 com perfis fictícios. Não acessa o AD nem o portal.
const test = require('node:test')
const assert = require('node:assert/strict')
const modulosRH = ['comunicados','carrossel','aniversários','boas-vindas','calendário',
                   'documentos','treinamentos','indicadores','FAQ']
const exclusivosTI = ['links','permissões','configurações','auditoria']
const rh = {id:1, individual:true, autorizada:true, area:'RH'}
const ti = {...rh, id:2, area:'TI'}
const coletiva = {...rh, individual:false}
const aviso = {autor:1, modulo:'comunicados', area:'RH', inicio:9, fim:11, versao:1}

function gerencia(conta, modulo) {
  if (!conta?.individual || !conta.id || !conta.autorizada) return false
  if (modulosRH.includes(modulo)) return ['RH','TI'].includes(conta.area)
  return exclusivosTI.includes(modulo) && conta.area === 'TI'
}
function publicar(item, conta) {
  if (!gerencia(conta,item.modulo)) return null
  return {...item, publicada:item.versao, publicadoPor:conta.id}
}
function visivel(item, conta, hora) {
  return !!item.publicadoPor && item.publicada === item.versao &&
    !item.retirado && item.inicio <= hora && hora < item.fim &&
    (item.geral === true || (conta?.individual === true && conta.area === item.area))
}
const publicado = publicar(aviso,rh)
test('RH autorizado publica a própria versão diretamente',()=>{
  assert.equal(publicado.publicadoPor,aviso.autor)
  assert.equal(visivel(publicado,rh,9),true)
})
test('RH gerencia nove módulos e TI gerencia todos os treze',()=>{
  for(const modulo of [...modulosRH,...exclusivosTI]){
    assert.equal(gerencia(rh,modulo),modulosRH.includes(modulo))
    assert.equal(gerencia(ti,modulo),true)
  }
})
test('nenhuma delegação implícita ou edição por conta coletiva',()=>{
  for(const perfil of [null,coletiva,{...rh,autorizada:false},{...ti,individual:false},{...rh,area:'Outra'}])
    assert.equal(publicar(aviso,perfil),null)
})
test('rascunho, alteração não publicada, vigência e retirada',()=>{
  for(const item of [aviso,{...publicado,versao:2},{...publicado,retirado:true}])
    assert.equal(visivel(item,rh,9),false)
  for(const h of [8,11]) assert.equal(visivel(publicado,rh,h),false)
})
test('troca fictícia de RH para conta coletiva e outro setor',()=>{
  const outro = {...ti,area:'Financeiro',autorizada:false}
  for(const perfil of [rh,null,coletiva,outro]){
    assert.equal(visivel(publicado,perfil,10),perfil===rh)
    assert.equal(visivel({...publicado,geral:true},perfil,10),true)
  }
})

// Proposta para discussão com o RH, sem dados reais ou integração corporativa.
function perfil(pessoa, conta, validacaoRH) {
  if (!validacaoRH || conta?.individual !== true || !conta.id) return {}
  const {nome, departamento, cargo, email} = pessoa
  return pessoa.retirarFoto ? {nome, departamento, cargo, email}
    : {nome, departamento, cargo, email, foto:pessoa.foto}
}
function muralAniversarios(pessoa, validacaoRH) {
  if (!validacaoRH || pessoa.retirarAniversario || !pessoa.autorizouAniversario) return []
  return [{nome:pessoa.primeiroNome, dia:pessoa.dia, mes:pessoa.mes}]
}
const exemplo = {nome:'Ana Exemplo', primeiroNome:'Ana', dia:12, mes:5, ano:1990,
  departamento:'Exemplo', cargo:'Analista', email:'ana@example.invalid',
  foto:'imagem fictícia', autorizouAniversario:true}
test('perfil restrito e exceção mínima de aniversário no mural geral',()=>{
  for(const conta of [null,coletiva]) assert.deepEqual(perfil(exemplo,conta,true),{})
  assert.deepEqual(muralAniversarios(exemplo,true),[{nome:'Ana',dia:12,mes:5}])
  assert.equal(perfil(exemplo,rh,true).foto,exemplo.foto)
  assert(!('ano' in perfil(exemplo,rh,true)))
})
test('sem validação do RH ou sem autorização do aniversário, ocultar os campos aplicáveis',()=>{
  assert.deepEqual(perfil(exemplo,rh,false),{})
  assert.deepEqual(muralAniversarios(exemplo,false),[])
  assert.deepEqual(muralAniversarios({...exemplo,autorizouAniversario:false},true),[])
})
test('pedidos de retirada independentes para foto e aniversário',()=>{
  const semFoto = {...exemplo,retirarFoto:true}
  const semData = {...exemplo,retirarAniversario:true}
  assert(!('foto' in perfil(semFoto,rh,true)))
  assert.equal(muralAniversarios(semFoto,true).length,1)
  assert.equal(perfil(semData,rh,true).foto,exemplo.foto)
  assert.deepEqual(muralAniversarios(semData,true),[])
})
