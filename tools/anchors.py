s=open('orig/js/freelance.js',encoding='utf-8',errors='replace').read()
anchors={
 'FreelanceStrings 注册表':'(function(L){"use strict";var p=L.FreelanceStrings=L.FreelanceStrings||{}',
 'FreelanceLang 引擎':'L.FreelanceLang=Object.freeze({create:l,choose:u,names:c,offered:V})',
 'FreelanceLang 工厂头':'var p=/\\{([A-Za-z_][A-Za-z0-9_]*)\\}/g',
 'FreelanceDataText 引擎':'L.FreelanceDataText=Object.freeze({create:c})',
 '语言启动 IIFE':'var L=!1,p="freelance_language_v1"',
 '国旗命名 Q()':'function Q(e){return"flag"+e.split("-")',
 '设置页语言行':'settings-language',
 'data.* 应用':'F=FreelanceDataText.create({tables:h})',
 '页面翻译 te()':'"\0";function te(e){var t=e||document',
}
for k,v in anchors.items():
    i=s.find(v)
    print(k, '->', i, '| line', s.count(chr(10),0,i)+1 if i>=0 else '-')
