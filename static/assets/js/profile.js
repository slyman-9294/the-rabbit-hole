// Profile page: draws the 'Last 4 weeks' activity grid
var h=document.getElementById('pf-heat'),lv=[0,1,0,2,1,0,3,1,2,0,0,1,2,3,0,1,1,2,0,3,2,1,0,2,3,3,2,3];
lv.forEach(function(l){var i=document.createElement('i');if(l)i.className='l'+l;h.appendChild(i)});
