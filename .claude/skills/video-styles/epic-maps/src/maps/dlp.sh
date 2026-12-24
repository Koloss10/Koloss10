A='history-video-stills/1.0 (generic client)'; B=https://upload.wikimedia.org/wikipedia/commons
while read k p; do [ -s por/$k.img ] && file por/$k.img | grep -qE "JPEG|PNG" || { curl -sfL -m 40 -A "$A" -o por/$k.img "$B/$p" || echo FAIL $k; sleep 12; }; done <<'L'
ney e/e9/Marechal_Ney.jpg
erl 2/21/Larivi%C3%A8re_-_Jean-Baptiste_Drouet_d%27Erlon_%281765-1844%29_-_MV_1179.jpg
rei b/b5/Honor%C3%A9-Charles-Michel-Joseph_Reille_%281775-1860%29.jpg
lob 8/89/Georges_Mouton%2C_comte_de_Lobau_%281770-1838%29%2C_mar%C3%A9chal_de_France.jpg
van 9/96/G%C3%A9n%C3%A9ral_Dominique_Joseph_Ren%C3%A9_Vandamme_%284%29.jpg
ger 8/84/David_Etienne_Maurice_Gerard.jpg
dro 9/91/General_Antoine_Drouot.jpg
kel b/bd/Kellermann%2C_Francois_Etienne.jpg
ora 0/04/King_Willem_II.jpg
hil b/b0/Lieutenant-General_Rowland_Lord_Hill%2C_1819.jpg
uxb 4/4f/Henry_William_Paget%2C_1st_Marquess_of_Anglesey_by_William_Salter.jpg
pic d/de/Lieutenant-General_Sir_Thomas_Picton_A17581.jpg
zie 9/97/GrafVonZieten.png
pir 4/48/Georg_Dubislav_Ludwig_von_Pirch.png
thi 6/63/JohannAdolphvonThielmann.JPG
bul c/ce/Friedrich_Wilhelm_Freiherr_von_Bulow.jpg
sch d/d3/Karel_Filip_Schwarzenberg.jpg
bar c/cc/Barclay_de_Tolly_%28Dawe%29_%28cropped%29.jpg
gro b/b1/Emmanuel_de_Grouchy_2.jpg
L
