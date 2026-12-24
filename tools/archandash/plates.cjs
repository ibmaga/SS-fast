const ticks=(x,y,n,space,len)=>Array.from({length:n},(_,i)=>`<path d="M${x+i*space} ${y}v${len}"/>`).join('')
const diagrams={
  10:['The open corner','The terrace and the glazed wing frame two sides of the garden. The tree describes a third edge in shifting shade.',
    `<path fill="#dfc9ab" d="M90 37h330v59H162v156H90Z"/>
    ${ticks(93,38,17,4,213)}${ticks(162,38,64,4,57)}
    <path fill="#f4eee1" d="M162 96h258v57H162z"/><path d="M162 153v99M170 153h250m-248-4h5v5h-5zm123 0h5v5h-5zm119 0h5v5h-5z"/>
    <rect x="313" y="111" width="71" height="25" rx="3"/>
    ${[317,340,363].map(x=>`<path d="M${x} 109v-7h15v7m-15 29v7h15v-7"/>`).join('')}
    <g fill="#94a172" fill-opacity=".24" stroke="#626c4c"><circle cx="221" cy="189" r="72"/><circle cx="231" cy="186" r="59" stroke-dasharray="4 4"/><circle cx="222" cy="191" r="10" fill="#626c4c"/></g>
    <path d="M222 191l109 36h81M415 226h5" stroke="#626c4c"/><text x="346" y="220">Canopy</text>`],
  1:['Two lines of shade','The soffits carry the same rhythm of boards. Their reflection in the water shortens and breaks that rhythm.',
    `<path d="M72 196h381M88 196V40h264v156M103 196V120h230v76M104 111V54h229v57M90 111h262v9H88M352 169h77V98h-77M426 106l-74 52m0 9 74-52"/>
    <path fill="#c99059" d="M104 54h229l-33 20H131ZM103 120h230l-33 20H131Z"/>
    <path d="M131 74h169v37H131zm0 66h169v56H131zM163 74v37m46-37v37m49-37v37m0 29v56m-95-56v56"/>
    <path fill="#bacdd1" d="M106 208h230l46 46H63Z"/>
    ${ticks(135,211,18,10,9)}
    <path d="M111 227h120m48 0h64M92 237h117m38 0h78m-206 10h184"/>`],
  17:['The smaller measure','A low division in the tall window wall brings the entrance back to the scale of a person.',
    `<path fill="#d4b490" d="M64 232V79h202v153h-14V111H78v121Z"/>${ticks(68,80,49,4,30)}
    <path d="M39 232h430M156 232V111m43 121V111m-121 70h174m-52-34h52m14-19h174v104m-174-79h174m-174 27h174m-174 26h174M145 79l14-43 145 33-38 10"/>
    <g fill="#a25633" stroke="#a25633"><circle cx="185" cy="183" r="5"/><path d="M181 191q4-4 8 0l3 20h-4v21h-2l-2-19-3 19h-2l2-21h-3z"/></g>
    <path d="M68 251h195M68 246v10m195-10v10M156 251v-5m44 5v-5"/>`]
}
module.exports=id=>{
  if(!diagrams[id])return ''
  const [name,caption,art]=diagrams[id]
  return `<figure class="plate"><svg role="img" aria-label="${caption}" viewBox="0 0 510 290" fill="none" stroke="#534b40" stroke-width="1.05" stroke-linejoin="round">${art}</svg><figcaption><span class="label">Sketchbook · ${name}</span>${caption} Schematic, not to scale.</figcaption></figure>`
}
