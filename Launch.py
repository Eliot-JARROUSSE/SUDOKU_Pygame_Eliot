# -*- encode: Utf-8 -*-

from collections import namedtuple
from math import inf,sqrt
# Simplement inutile
import asyncio
# plutôt utile quand même pour la gestion de fichiers
import os
# "secure" import
try:
    from pygame import *
except:
    os.system("python -m pip install pygame")
    from pygame import *

try:
    import threading
except:
    os.system("python -m pip install threading")
    import threading
    
# Structure sudoku
from create_sudoku import Sudoku
# Enregistrement des captures d'écrant
from tkinter import filedialog
# Structures de donnée
from Chap3_Exercice3V2 import File
# Fonctions utilitaires
from util import *


Theme = namedtuple("theme",["bg","clavier","btname",'bgimage'])
MODERN = Theme((172, 172, 172),(65, 65, 65),"ModernCase","loadModern")
CLASSIC = Theme((108, 184, 236),(184, 236, 108),"SudokuCase","loadClassic")

Window = namedtuple("fenetre",["w","i","misc"])

# En cours mais pas pour maintenant car ça sers pas vraiment
class Trajet:
    DROITE = 1
    ARC45 = 2
    ARC90 = 3
    VAGUE = 4
    
    def __init__(self,x,y) -> None:
        self.points = (x,y)
        self.x = x
        self.y = y
    
    @property
    def points(self):
        return self.__points
    
    @points.setter
    def Setpoints(self,xy):
        try:
            self.__points
        except AttributeError:
            self.__points = File()
        self[self.DROITE] = xy
    
    @points.deleter
    def Removepoints(self):
        self.__points = File()
    
    def travel(self,step):
        dest = self.points[1]
        if dest[2] == self.DROITE:
            dist = sqrt((dest[0]-self.x)**2 + (dest[1]-self.y)**2)
            xUn = (dest[0]-self.x)/dist
            yUn = (dest[1]-self.y)/dist
            self.x += xUn * step
            self.y += yUn * step
        elif dest[2] == self.ARC90:
            origine = self.points[0]
    
    def __delattr__(self, __name: str) -> None:
        del self.points[__name]
        
    def __setattr__(self, __name: str, __value) -> None:
        if not isinstance(__value,tuple) or len(__value) != 2:
            raise TypeError('les points ne doivent etre des tuples x,y')
        if not __name in [self.DROITE,self.ARC45,self.ARC90,self.VAGUE]:
            raise ValueError('la clef dois etre une des valeurs numeriques definie')
        self.__points.push((__value[0],__value[1],__name))


# Gestion des sprites ///////////////////////////////////////////////////////////////////////////

from image import Image

# Chargement ////////////////////////////////////////////////////////////////////////////////////

def loadPage(fenetre:Surface,operation,argument):
    """permet de générer une page de chargement pendant l'execution d'une oppération coûteuse

    Args:
        fenetre (Surface): la fenetre d'execution
        operation (function): fonction à executer
        argument (any): arguments de la fonction
    """
    size =fenetre.get_rect().size
    calque = Surface(size,SRCALPHA) # calque transparant
    loadimage = Image('loadImage') # image de chargement
    loadimage.add(35,150,"default",True,1)
    loadimage.resize(300)
    t = threading.Thread(target=operation,args=argument)
    # crée un nouveau fil dans lequel l'opération vas s'effectuer
    t.start() # lance le l'execution du fil
    bg = image.fromstring(image.tostring(fenetre,"RGB"),size,"RGB")
    # capture l'arrière plan
    clock = time.Clock()
    while threading.active_count() > 1: # tant qu'il y a au moins deux fils d'éxecution
        clock.tick(60) # 60 images par secondes (fluide)
        fenetre.blit(bg,(0,0))
        # replace l'arrière plan
        calque.fill((0,0,0,170))
        loadimage.draw(calque)
        fenetre.blit(calque,(0,0))
        display.flip()
        


# Gestion des interactions //////////////////////////////////////////////////////////////////////

class Interactions:
    def __init__(self,fenetre:Surface) -> None:
        self.window = fenetre
        self.secsize = self.window.get_rect().size[0],self.window.get_rect().size[1]
        self.sections = [[[] for _ in range(10)] for _ in range(10)]
        self.__interactions = []
        
        
    @property
    def interactions(self):
        """donne l'ensemble des interactions

        Returns:
            list: liste des interactions
        """
        return self.__interactions.copy()
    
    def section(self,coord):
        """donne les coordonées de la section corespondant au coordonées coord de la fenetre.

        Args:
            coord(tuple[int,int]): coordonées sur la fenetre.
        Returns:
            tuple[int,int]: coordonées de la section.
        """
        if coord[0] >= self.secsize[0]:
            coord = self.secsize[0]-1,coord[1]
        if coord[1] >= self.secsize[1]:
            coord = coord[0],self.secsize[1]-1
        return coord[0]//(self.secsize[0]//10), coord[1]//(self.secsize[1]//10)
    
    def addInteraction(self,objet,rect:Rect):
        """Ajoute une interaction

        Args:
            objet(any): objet quelconque avec lequel interagir
            rect(pygame.Rect): position et taille de l'objet
        """
        a,b = self.section(rect.topleft), self.section(rect.bottomright)
        for l in range(b[1]-a[1]+1): # répète <la largeur (en section occupée) de l'objet> fois
            for c in range(b[0]-a[0]+1): # ... <la longeur ...
                self.sections[a[1]+l][a[0]+c].append(objet)
                # ajoute l'objet à chaques section qu'il occupe
        self.__interactions.append(objet)
        # ajoute l'objet à la liste des interactions

    def removeInteraction(self,objet,rect:Rect):
        """Retire une interaction

        Args:
            objet(any): objet quelconque avec lequel interagir
            rect(pygame.Rect): position et taille de l'objet
        """
        a,b = self.section(rect.topleft), self.section(rect.bottomright)
        for l in range(b[1]-a[1]+1):
            for c in range(b[0]-a[0]+1):
                self.sections[a[1]+l][a[0]+c].remove(objet)
        self.__interactions.remove(objet)
        
    def interact(self,coord):
        """Appelé quand la souris est cliqué

        Args:
            coord(tuple[int,int]): position de la souris
        """
        x,y = self.section(coord)
        for obj in self.sections[y][x]:
            obj.react(coord[0],coord[1])

# ///////////////////////// Boutons

class Bouton:
    def __init__(self,fenetre:Interactions,topleft,botomright,interaction_command,**options) -> None:
        """initialisation du bouton

        Args:
            topleft (tuple[int,int]): coordonné du point en haut à gauche
            botomright (tuple[int,int]): coordonnés du point en bas à droite
            interaction_command (function): fonction activé lorsque le bouton est cliqué (bouton en parametre)
            
            rounded (bool): si le bouton à des coins arrondis. default: False
             rayon (int): le rayon des arrondis. default: 3
            color (tuple[int,int,int]): la couleur du bouton, si None, le bouton est transparent. default: None
            texte (str): le texte du bouton. default: ""
             police (str.path): la police à utiliser pour le texte. default: None
             font_size (int): la taille de la police. default: 18
             font_color (tuple[int,int,int]): couleur du texte. default: NOIR (0,0,0)
            enable (bool): si le bouton est actif. default: True
            hidecontent (any): contenu caché du bouton. default: None
            image (tupple[Image,str,bool,int]): tuple d'une image, le mode du sprite, si il est animé et son délais. default: None 
        """
        self.window = fenetre.window
        self.interactions = fenetre
        # les quatres coins du rectangle
        self.p1 = topleft
        self.p2 = topleft[0],botomright[1]
        self.p3 = botomright
        self.p4 = botomright[0],topleft[1]
        
        # autres initialisations (voir docstring)
        self.interaction = interaction_command
        self.rounded = options.get("rounded",False)
        self.rayon = options.get("rayon",3)
        self.color = options.get("color",None)
        self.texte = options.get("texte","")
        self.police = options.get("police",None)
        self.font_size = options.get("font_size",18)
        self.font_color = options.get("font_color",NOIR)
        self.enable = options.get("enable",True)
        self.hidecontent = options.get("hidecontent",None)
        # traitement de l'image
        img = options.get("image",None)
        if not isinstance(img,(tuple,list)) or len(img) != 4 or not isinstance(img[0],Image):
            # si l'image n'est pas un tuple ou une liste de longeur 4
            # ou que le premier élément n'est pas une Image
            self.image = None
        else:
            self.image = img[0]
            # ajout du sprite à l'Image
            self.image.add(self.p1[0],self.p1[1],img[1],img[2],img[3],"Bouton"+str(self.p1)+self.texte)
            # taille de l'image
            x,y = self.image.spritesById["Bouton"+str(self.p1)+self.texte][0].rect.size
            if x >= y: # globalement, change la taille de manière à ce que l'image rentre dans le rectange du bouton
                self.image.resize(self.p3[0]-self.p1[0],"Bouton"+str(self.p1)+self.texte)
            else:
                self.image.resize(x*(self.p3[1]-self.p1[0])/y,"Bouton"+str(self.p1)+self.texte)
        # initialisations fonctionnelles
        self.active = False # le bouton ne réagiras pas avant d'avoir été affiché une fois
        self.hide = False # le bouton ne seras pas caché
        # le bouton réagiras à chaques clics
        self.apui = (self.color,self.color,0) # pas de degrés de noirceur
        self.colorDegree = (self.color,0) # pas de degrés de couleurs
        
    @property
    def hide(self):
        """Si le bouton est caché
        """
        return self.__hide
    @hide.setter
    def hide(self,v):
        try:
            bool(v)
        except:
            raise ValueError("hide est de type bool")
        else:
            try:
                self.hide
            except:
                self.__hide = not v
            # si le bouton se cache, on le retire des interaction
            if v and not self.hide:
                self.interactions.removeInteraction(self,Rect(self.p1,(self.p3[0]-self.p1[0],self.p3[1]-self.p1[1])))
            # si le bouton se montre, on l'ajoute aux interaction
            elif not v and self.hide:
                self.interactions.addInteraction(self,Rect(self.p1,(self.p3[0]-self.p1[0],self.p3[1]-self.p1[1])))
            self.__hide = v
    
    def react(self,x,y):
        """réagis aux interactions de la souris

        Args:
            x (int): abscisse
            y (int): ordoné
        """
        # globalement dans tous les cas ou le bouton n'est pas actif
        if self.hide or not self.active or not self.enable:
            return
        # si les coins ne sont pas arrondis (simple)
        if not self.rounded:
            if in_rect(self.p1,self.p3,(x,y)):
                self.interaction(self)
                self.clic()
        else: # sinon (pas simple)
            # schema explicatif:
            #   ./schema_rounded_rectangle.png
            if in_rect((self.p1[0]+self.rayon,self.p1[1]),(self.p3[0]-self.rayon,self.p3[1]),(x,y)) or \
                    in_rect((self.p1[0],self.p1[1]+self.rayon),(self.p3[0],self.p3[1]-self.rayon),(x,y)) or \
                    in_cercle((self.p1[0]+self.rayon,self.p1[1]+self.rayon),(x,y),self.rayon) or \
                    in_cercle((self.p2[0]-self.rayon,self.p2[1]+self.rayon),(x,y),self.rayon) or \
                    in_cercle((self.p3[0]-self.rayon,self.p3[1]-self.rayon),(x,y),self.rayon) or \
                    in_cercle((self.p4[0]+self.rayon,self.p4[1]-self.rayon),(x,y),self.rayon):
                self.interaction(self)
                self.clic()
    
    def clic(self,degre=80):
        """assombris le bouton temporament

        Args:
            degre (int, optional): le degrés d'assombrissement. Defaults to 80.
        """
        self.apui = (color_darken(self.color,degre), self.color,degre)
    
    def affiche(self,window=None):
        """affiche le bouton dans la fenêtre

        Args:
            fenetre (Surface): la fenêtre où afficher le bouton
        """
        if self.hide:
            return
        
        if window is None:
            window = self.window
        
        larg = self.p3[1]-self.p1[1] # largeur
        long = self.p3[0]-self.p1[0] # longueur
        
        if self.colorDegree[0] != self.color:
            x,y,z = self.color[0] - self.colorDegree[0][0], self.color[1] - self.colorDegree[0][1], self.color[2] - self.colorDegree[0][2]
            dist = sqrt(x**2+y**2+z**2)
            self.colorDegree = ((min(int(self.colorDegree[0][0]+(x/dist)*self.colorDegree[1]),255),
                                 min(int(self.colorDegree[0][1]+(y/dist)*self.colorDegree[1]),255),
                                 min(int(self.colorDegree[0][2]+(z/dist)*self.colorDegree[1]),255)
                                ),self.colorDegree[1])
            # travail de déplacement vectoriel sur la palette de couleur
            color = self.colorDegree[0]
        else:
            apui = self.apui
            color = apui[0]
            # désassombrissement de la couleur progressif
            if apui[2]:
                self.apui = (color_darken(apui[1],apui[2]-2),apui[1],apui[2]-4)
                
        if self.color is not None:
            # construction du rectangle
            if self.rounded and self.rayon is not None:
                if self.rayon*2 > (self.p3[0]-self.p1[0]):
                    # si le rayon est superieur à la moitié de la longueur du rectangle
                    self.rayon = (self.p3[0]-self.p1[0])/2
                    # le rayon est égal à la moitié de la longueur du rectangle (pas très utile)
                r = draw.rect(window,color,(self.p1[0],self.p1[1],long,larg),border_radius=self.rayon)
            else:
                r = draw.rect(window,color,(self.p1[0],self.p1[1],long,larg))
        
        if self.image is not None:
            # dessine l'image
            self.image.draw(window)
        
        if self.texte:
            # ajoute le texte
            ft = font.Font(self.police,self.font_size)
            txt = ft.render(self.texte,True,self.font_color)
            rect = txt.get_rect()
            rect.center = r.center
            self.window.blit(txt,rect)
        self.active = True


# ///////////////////////// Touches

class Myclavier:
    
    # tableau des touches ###############
    minChar = [
        [
            "1","2","3","4","5","6","7","8","9","0",")","="
        ],
        [
            "tab","a","z","e","r","t","y","u","i","o","p","^"
        ],
        [
            "ver maj","q","s","d","f","g","h","j","k","l","m","["
        ],
        [
            "supr","<","x","c","v","b","n",".",":","up","!"
        ],
        [
            "ctrl","alt","space","@",",","left","down","right","Enter"
        ]
    ]
    majChar = [
        [
            "&","é","\"","'","(","-","è","_","ç","à","]","+"
        ],
        [
            "tab","A","Z","E","R","T","Y","U","I","O","P","¨"
        ],
        [
            "ver maj","Q","S","D","F","G","H","J","K","L","M","%"
        ],
        [
            "supr",">","X","C","V","B","N",";","up","/","§"
        ],
        [
            "ctrl","alt","space","@","?","left","down","right","Enter"
        ]
    ]
    numChar = [
        [
            "7","8","9"
        ],
        [
            "4","5","6"
        ],
        [
            "1","2","3"
        ],
        [
            "supr","0","Enter"
        ]
    ]
    
    
    def __init__(self,fenetre:Interactions,topleft,botomright,color) -> None:
        """initialisation du clavier

        Args:
            window (Surface): la fenêtre d'affichage
            topleft (tuple[int,int]): point en haut à gauche
            botomright (tuple[int,int]): point en bas à droite
            color (tuple[int,int,int]): couleur des boutons du clavier
        """
        # initialisation de variable
        self.p1 = topleft
        self.p2 = botomright
        self.down = False
        self.window = fenetre.window
        self.interactions = fenetre
        self.commands = {} # dictionnaire de commandes associé aux touches
        longeur = (self.p2[0] - self.p1[0])
        largeur = (self.p2[1] - self.p1[1])
        self.longeur = longeur
        self.largeur = largeur
        self.hide = False
        longeurDiv = longeur/12
        largeurDiv = largeur/5
        
        self.majlock = False # permet de changer l'état "majuscule" quand on appuis sur le bouton
        # (et pas seulement grâce à la touche)
        def capschange(x):
            self.majlock = not self.isMaj()

        x1,x2 = self.p1[0] + pourcent(longeurDiv,5),self.p1[0] + longeurDiv - pourcent(longeurDiv,5)
        y1,y2 = self.p1[1] + pourcent(longeurDiv,5),self.p1[1] + largeurDiv - pourcent(largeurDiv,5)
        
        #      x1     X2
        #      '      '  ← longueur / 12 colones de touches
        # y1 -    
        #         
        #        
        # y2 -  
        #    ↑ 
        # largeur / 5 rangés de touches
        
        toucheColor = color
        self.minBoutons = [] # boutons minuscules
        hidevar = [1]
        for lignes in self.minChar:
            lign = []
            x1,x2 = self.p1[0] + pourcent(longeurDiv,5),self.p1[0] + longeurDiv - pourcent(longeurDiv,5)
            for b in lignes:
                if b == "space":
                    x2 += 3*longeurDiv # la barre espace est 4x plus longue que les autres
                elif b == "supr":
                    x2 += longeurDiv # la touche supr est 2x plus longue que les autres
                
                lign.append(Bouton(self.interactions,(x1,y1),(x2,y2),self.interact,color=toucheColor,texte=b,police=None))
                self.add_command(b,None)
                lign[-1].hide = hidevar
                if b == 'space':
                    x1 += 3*longeurDiv
                elif b == "supr":
                    x1 += longeurDiv
                x1 += longeurDiv
                x2 += longeurDiv
            y1 += largeurDiv
            y2 += largeurDiv
            self.minBoutons.append(lign)
        
        x1,x2 = self.p1[0] + pourcent(longeurDiv,5),self.p1[0] + longeurDiv - pourcent(longeurDiv,5)
        y1,y2 = self.p1[1] + pourcent(longeurDiv,5),self.p1[1] + largeurDiv - pourcent(largeurDiv,5)
        self.majBoutons = []
        hidevar = [1]
        for lignes in self.majChar:
            lign = []
            x1,x2 = self.p1[0] + pourcent(longeurDiv,5),self.p1[0] + longeurDiv - pourcent(longeurDiv,5)
            for b in lignes:
                if b == "space":
                    x2 += 3*longeurDiv
                elif b == "supr":
                    x2 += longeurDiv
                elif b == "ver maj":
                    toucheColor = color_darken(CIANT,60)
                else:
                    toucheColor = color
                lign.append(Bouton(self.interactions,(x1,y1),(x2,y2),self.interact,color=toucheColor,texte=b,police=None))
                lign[-1].hide = hidevar
                if b == 'space':
                    x1 += 3*longeurDiv
                elif b == "supr":
                    x1 += longeurDiv
                x1 += longeurDiv
                x2 += longeurDiv
            y1 += largeurDiv
            y2 += largeurDiv
            self.majBoutons.append(lign)
        
        longeurDiv = longeur/3
        largeurDiv = largeur/4
        x1,x2 = self.p1[0] + pourcent(longeurDiv,5),self.p1[0] + longeurDiv - pourcent(longeurDiv,5)
        y1,y2 = self.p1[1] + pourcent(longeurDiv,5),self.p1[1] + largeurDiv - pourcent(largeurDiv,5)
        self.numBoutons = []
        hidevar = [1]
        for lignes in self.numChar:
            lign = []
            x1,x2 = self.p1[0] + pourcent(longeurDiv,5),self.p1[0] + longeurDiv - pourcent(longeurDiv,5)
            for b in lignes:
                lign.append(Bouton(self.interactions,(x1,y1),(x2,y2),self.interact,color=toucheColor,texte=b,police=None))
                lign[-1].hide = hidevar
                x1 += longeurDiv
                x2 += longeurDiv
            y1 += largeurDiv
            y2 += largeurDiv
            self.numBoutons.append(lign)
        
        self.add_command("ver maj",capschange)
        self.add_command("capslock",capschange)
        self.add_command("return",None)
        self.add_command("backspace",None)
        self.add_command("any",None)
        self.interactions.addInteraction(self,Rect(self.p1,(self.longeur,self.largeur)))
        self.num = False
    
    def react(self,x,y):
        """permet de fermer le clavier quand la souris ne le touche pas

        Args:
            x (int): abscisse souris
            y (int): ordonné souris
        """
        if not in_rect(self.p1,self.p2,(x,y)): # possible car comme le calvier est forcement appel� AVANT les autres utilisations
            self.hide = True
    
    def touche_place(self,touche,maj=False):
        """renvois la position de la touche sur le clavier
        par des coordonnées (x,y)

        Args:
            touche (str): la touche cherché
            maj (bool, optional): si on est en majuscule. Defaults to False.

        Returns:
            tuple[int,int]: coordonées de la touche
        """
        if not maj: # Si on est en majuscule
            outil = self.minChar
        else:
            outil = self.majChar
        
        x = None
        for y in range(len(outil)):
            try:
                x = outil[y].index(touche)
            except:
                continue # si pas dans la liste quoi
            else:
                break # si dans la liste quoi
        # si on trouve pas de x adapté on est dans la muise quoi
        return x,y

    def interact(self,touche:str,bouton=True):
        """interagis pour chaques touches appuyé

        Args:
            touche (str | Bouton): la touche en question
            bouton (bool, optional): si c'est en réaction par rapport aux boutons (et non aux clavier). Defaults to True.
        """
        if not bouton:
            mink = key.name(touche)
            if mink == "backspace":
                x,y = 0,3
            elif mink == "return":
                x,y = 8,4
            elif mink == "caps lock":
                x,y = 0,2
            else:
                x,y = self.touche_place(mink)
            if x is None: return
            if self.isMaj(): # si on est en majuscule quoi
                self.majBoutons[y][x].clic()
                for cmd in self.commands.get(self.majChar[y][x],[]):
                    cmd(self.majBoutons[y][x])
                for cmd in self.commands.get("any",[]):
                    cmd(self.majBoutons[y][x])
            else:
                self.minBoutons[y][x].clic()
                for cmd in self.commands.get(self.minChar[y][x],[]):
                    cmd(self.minBoutons[y][x])
                for cmd in self.commands.get("any",[]):
                    cmd(self.minBoutons[y][x])
        else:
            touche.clic()
            for cmd in self.commands.get(touche.texte,[]):
                cmd(touche)
            for cmd in self.commands.get("any",[]):
                cmd(touche)
    
    def isMaj(self):
        """si le clavier est en majuscule

        Returns:
            bool: Vrais si le clavier est en majuscule
        """
        return xor(key.get_mods() & KMOD_SHIFT,(self.majlock))
    
    def affiche(self):
        """affiche le clavier
        """
        num = self.num
        if not self.hide:
            calque = Surface((self.longeur,self.largeur),SRCALPHA)
            calque.fill((0,0,0,70))
            self.window.blit(calque,self.p1)
        
        if not self.isMaj() or num or self.hide:
            if not self.majBoutons[0][0].hide:
                for l in self.majBoutons:
                    for i in l:
                        i.hide = True
        else:
            boutons = self.majBoutons
            if boutons[0][0].hide:
                for l in self.majBoutons:
                    for i in l:
                        i.hide = False
            for ligne in boutons:
                for b in ligne:
                    b.affiche()
        
        if self.isMaj() or num or self.hide:
            if not self.minBoutons[0][0].hide:
                for l in self.minBoutons:
                    for i in l:
                        i.hide = True
        else:
            boutons = self.minBoutons
            if boutons[0][0].hide:
                for l in self.minBoutons:
                    for i in l:
                        i.hide = False
            for ligne in boutons:
                for b in ligne:
                    b.affiche()
        
        if not num or self.hide:
            if not self.numBoutons[0][0].hide:
                for l in self.numBoutons:
                    for i in l:
                        i.hide = True
        else:
            boutons = self.numBoutons
            if boutons[0][0].hide:
                for l in self.numBoutons:
                    for i in l:
                        i.hide = False
            for ligne in boutons:
                for b in ligne:
                    b.affiche()

    
    def add_command(self,touche,command):
        """ajoute une commande de touche au clavier

        Args:
            touche (str): la touche à laquelle réagir (ou any)
            command (function): la fonction à effectuer
        """
        LISTE = self.commands.get(touche,[])
        if command is not None:
            LISTE.append(command)
        self.commands[touche] = LISTE


# Entrée de texte ///////////////////////////////////////////////////////////////////////////////
# (Inutilisé)
class SimpleTexteInput:
    def __init__(self,clavier:Myclavier,point,longeur,nb_char=inf,police=None,taille=18,
                 initialContent="",backgroundText="",bannedChar=[],numerique=False,alphaNum=False) -> None:
        """initialise l'entrée

        Args:
            clavier(Myclavier):
            point(tuple[int,int]): point en haut à gauche de l'entrée de texte
            longeur(int/float): la longeur de l'entrée de texte
            nb_char(int/float): le nombre de charactères maximum. default: inf
            police(pygame.font.Font): police d'écriture. default: None
            taille(int): taille de la police. default: 18
            initialContent(str): contenu par défaut dans l'E.D.T(entrée de texte). default: ""
            backgroundText(str): contenu textuel en arrière plan. default: ""
            bannedChar(str): liste des charactères interdits. default: []
            numerique(bool): si l'E.D.T est uniquement numérique. default: False
            alphaNum(bool): si l'E.D.T est uniquement alpha-numérique. default: False
        """
        self.point = point
        self.longeur = longeur
        self.taille = taille
        ft = font.Font(police,taille)
        self.font = ft
        self.largeur = ft.get_linesize() + 10
        self.nb_char = nb_char
        self.backgroundText = backgroundText
        self.texte = initialContent
        self.banned = bannedChar
        self.alerte = ""
        self.end = False
        clavier.add_command("any",self.addTexte)
        self.clavier = clavier
        self.window = clavier.window
        self.numerique = numerique
        self.alphanum = alphaNum
        # si l'on clique sur l'entrée de texte, le clavier apparaît
        clavier.interactions.addInteraction(self,Rect(point,(self.longeur,self.largeur)))
    
    def addTexte(self,x:Bouton):
        """Permet d'ajouter un charactère

        Args:
            x(Bouton): le bouton du clavier correspondant à un charactère
        """
        letre = x.texte
        if letre in self.banned or (self.numerique and (not letre.isdecimal()) and len(letre) == 1) or (self.alphanum and (not letre.isalnum()) and letre != "_"):
            self.alerte = f"charactère interdit ! ({letre})"
            return
        
        if len(letre) == 1:
            if len(self.texte) == self.nb_char:
                self.alerte = f"limite de charactères atteinte ! ({self.nb_char} charactères)"
                return
            
            self.texte += letre
        elif letre == "enter":
            self.end = True
        elif letre == "supr":
            self.texte = self.texte[:-1]
        elif letre == "space":
            if len(self.texte) == self.nb_char:
                self.alerte = "limite de charactères atteinte ! ({self.nb_char} charactères)"
                return
            
            self.texte += " "
        #elif letre == "up":
        self.alerte = ""

    def react(self,x,y):
        """si l'on clique sur l'entrée de texte, le clavier apparaît"""
        if in_rect(self.point,(self.point[0]+self.longeur,self.point[1]+self.largeur),(x,y)):
            self.clavier.hide = False
        
    def affiche(self):
        """affiche le clavier

        Returns:
            str: si le clavier est fermé alors le contenu de l'E.D.T est renvoyé (sinon : None)
        """
        self.clavier.num = self.numerique
        self.clavier.affiche()
        calque = Surface((self.longeur,self.largeur),SRCALPHA)
        calque.fill(color_alpha(NOIR,50))
        if not self.texte and self.backgroundText:
            back = self.font.render(self.backgroundText,True,NOIR)
            back.set_alpha(int(pourcent(255,50)))
            calque.blit(back,(pourcent(self.longeur,5),5))
        self.window.blit(calque,self.point)
        if self.texte:
            forder = self.font.render(self.texte,True,NOIR)
            x,y = forder.get_size()
            i = 1
            while x >= self.longeur-10:
                forder = self.font.render(self.texte[i:],True,NOIR)
                x,y = forder.get_size()
                i += 1
            self.window.blit(forder,(self.point[0]+pourcent(self.longeur,5),self.point[1]+5))
        if self.alerte:
            ft = font.Font(None,int(pourcent(self.taille,70)))
            render = ft.render(self.alerte,True,ROUGE)
            self.window.blit(render,(self.point[0]+pourcent(self.longeur,5),self.point[1]+self.largeur+5))
        if self.end:
            return self.texte


# Sudoku ////////////////////////////////////////////////////////////////////////////////////////

class PygameSudoku(Sudoku):
    """Gestion graphique du Sudoku"""
    def __init__(self,clavier:Myclavier,x,y,color,image,width=360) -> None:
        """initialise le sudoku

        Args:
            clavier(Myclavier): le clavier principal
            x(int): abscisse du point en haut à droite du sudoku
            y(int): ordonée du point en haut à droite du sudoku
            color(tuple[int,int,int]): couleur de fond du sudoku
            image(str): fichier image correspondant aux cases du sudoku
            width(int): largeur du sudoku. default: 360
        """
        super().__init__()
        self.image = Image(image)
        self.clavier = clavier
        self.window = clavier.window
        self.interactions = clavier.interactions
        self.screen = Surface((width,width),SRCALPHA)
        self.width = width
        self.x,self.y = x,y
        self.color = color
        self.levelsBouton = []
        # boutons level
        for i in range(5):
            mode = "enable"
            if i >= 2:
                mode = "disable"
            self.levelsBouton.append(Bouton(self.interactions,(self.width+self.x+5,60+40*i),(self.width+self.x+45,60+40*(i+1)),self.changeLevel,hidecontent=i,image=(Image("star"),mode,False,60)))
        
        loadPage(self.window,self.challenge,[2])
        # ajout de la commande clavier
        self.clavier.add_command("any",self.clavierInteract)
        # ajout du bouton-image de sauvegarde
        self.savebutton = Bouton(self.interactions,(self.width+self.x+5,5),(self.width+self.x+55,55),self.export,image=(Image("Save"),"default",True,10))
        self.level = 2
        # quand le sudoku n'est pas cliqué, plus aucunes cases n'est ciblée
        clavier.interactions.addInteraction(self,Rect(x,y,self.width,self.width))
    
    def changeTheme(self,theme:Theme):
        """change le theme du sudoku"""
        self.image = Image(theme.btname)
        self.color = theme.clavier
        taille = self.width/9
        for l in range(9):
            for c in range(9):
                case = self.getNum(c,l)
                enable = True
                if case == 0:
                    case = "default"
                    col = self.color
                elif not self.boutons[l*9+c].enable:
                    case = str(case)
                    col = color_darken(self.color,20)
                    enable = False
                else:
                    case = str(case)
                    col = self.color
                self.image.add(taille*c,taille*l,case,False)
                bt = Bouton(self.interactions,(taille*c,taille*l),(taille*(c+1),taille*(l+1)),self.interact,color=col,hidecontent=(c,l),enable=enable)
                self.boutons[l*9+c] = bt
        self.image.resize(taille)
    
    def challenge(self, level=None):
        """charge l'ensemble des cases du sudoku

        Args:
            level(int): le nouveau level de difficulté (1,2,3,4 ou 5). default: None (le level est inchangé)
        """
        if level in [1,2,3,4,5]:
            self.level = level
        super().challenge(self.level)
        self.image.remove()
        self.boutons = []
        taille = self.width/9
        for l in range(9):
            for c in range(9):
                case = self.getNum(c,l)
                if case == 0:
                    case = "default"
                    col = self.color
                else:
                    case = str(case)
                    col = color_darken(self.color,20) # on assombri les case non modifiables
                self.image.add(taille*c,taille*l,case,False)
                bt = Bouton(self.interactions,(taille*c,taille*l),(taille*(c+1),taille*(l+1)),self.interact,color=col,hidecontent=(c,l),enable=(case == "default"))
                self.boutons.append(bt)
        self.image.resize(taille)
        self.curent = None


    def changeLevel(self,bt:Bouton):
        """permet de changer de level au millieux d'une partie

        Args:
            bt(Bouton): boutons de levels
        """
        level = bt.hidecontent
        for i in range(5):
            if i <= level:
                self.levelsBouton[i].image.changeMode("enable",str(i+1))
            else:
                self.levelsBouton[i].image.changeMode("disable",str(i+1))
            self.levelsBouton[i].image.resize(40)
        loadPage(self.window,self.challenge,[level+1])
        
    
    def interact(self,bouton:Bouton):
        """ouverture du clavier quand un bouton du sudoku est cliqué"""
        self.clavier.num = True
        self.clavier.hide = False
        self.curent = bouton.hidecontent # case séléctionné
    
    def clavierInteract(self,bouton:Bouton):
        """changement (ou non) de la valeur de la case séléctionné"""
        if self.curent is None:
            return
        num = bouton.texte
        if not num.isdecimal():
            return
        taille = self.width/9
        if self.isOk(int(num),self.curent[0],self.curent[1]) or not int(num):
            self.add_case(int(num),self.curent[0],self.curent[1],True)
            if num == "0":
                num = "default"
            self.image.changeMode(num,str(self.curent[1]*9+self.curent[0]+1))
            self.image.resize(taille,str(self.curent[1]*9+self.curent[0]+1))
            if self.isComplete():
                self.changeLevel(Bouton(self.interactions,(0,0),(0,0),None,hidecontent=(self.level+1)%5))
        else:
            self.boutons[self.curent[1]*9+self.curent[0]].colorDegree = (ROUGE,4)
        
    
    def react(self,x,y):
        """quand le sudoku n'est pas cliqué, plus aucunes cases n'est ciblée"""
        taille = self.width/9
        if not in_rect((self.x,self.y),(self.x+taille*9,self.y+taille*9),(x,y)) and not in_rect(self.clavier.p1,self.clavier.p2,(x,y)):
            self.curent = None

    def affiche(self):
        """affiche le sprite"""
        if self.curent is not None:
            self.clavier.affiche()
        for b in self.levelsBouton:
            b.affiche()
        self.savebutton.affiche()
        for bt in self.boutons:
            bt.affiche(self.screen)
        self.image.draw(self.screen)
        draw.line(self.screen,NOIR,((self.width/3)-1, 0),(self.width/3-1, self.width),4)
        draw.line(self.screen,NOIR,((self.width/3)*2-1, 0),((self.width/3)*2-1, self.width),4)
        draw.line(self.screen,NOIR,(0, self.width/3-1),(self.width, self.width/3-1),4)
        draw.line(self.screen,NOIR,(0, (self.width/3)*2-1),(self.width, (self.width/3)*2-1),4)
        draw.lines(self.screen,NOIR,True,[(0,0),(self.width-1,0),(self.width-1,self.width-1),(0,self.width-1)],4)
        self.window.blit(self.screen,(self.x,self.y))
    
    def export(self,b):
        """sauvegarde la capture du sudoku dans le dossier spécifié"""
        def operation(self):
            file = filedialog.askdirectory()
            if not file: return
            i = "",0
            libre = True
            while libre:
                for f in os.scandir(file):
                    if f.is_file() and f.name == f"SUDOKU_screenshot{i[0]}.png":
                        i = f" ({i[1]+1})",i[1]+1
                    else:
                        libre = False
            image.save(self.screen, file+f"/SUDOKU_screenshot{i[0]}.png")
        loadPage(self.window,operation,[self])


# Main //////////////////////////////////////////////////////////////////////////////////////////

def main():
    X, Y = 370,600
    global th
    th = CLASSIC
    if th.bgimage is not None:
        global bg
        bg = Image(th.bgimage)
        bg.add(X//2-((Y-340)//2),320,"default",True,4)
        size = bg.spritesById["1"][0].image.get_rect().size
        bg.resize(size[0]*(Y-340)/size[1])
    else:
        bg = None
    
    # On initialise PyGame
    init()
    # puis on ouvre la fenetre
    fenetre = display.set_mode((X,Y))
    interactions = Interactions(fenetre)
    # on donne un nom à la fenetre
    display.set_caption("Sudoku")
    display.set_icon(image.load("./Sprites/sudokuIcon.png"))
    
    # On deffini l'horloge de la page
    clock = time.Clock()
    
    global cl
    cl = Myclavier(interactions,(0,310),(X,Y),th.clavier)
    global couleur
    couleur = th.bg
    ouvert = True
    global pause
    pause = False

    sudok = PygameSudoku(cl,5,5,th.clavier,th.btname,300)

    def ChangeTheme(bouton):
        def config():
            global th,cl,bg,couleur
            if th == CLASSIC:
                th = MODERN
            else:
                th = CLASSIC
            couleur = th.bg
            bg = Image(th.bgimage)
            bg.add(X//2-((Y-340)//2),320,"default",True,4)
            size = bg.spritesById["1"][0].image.get_rect().size
            bg.resize(size[0]*(Y-340)/size[1])
            cmd = cl.commands.copy()
            cl = Myclavier(interactions,cl.p1,cl.p2,th.clavier)
            cl.commands = cmd
            sudok.changeTheme(th)
            sudok.clavier = cl
        loadPage(fenetre,config,[])
    
    modeBt = Bouton(interactions,(310,280),(350,300),ChangeTheme,rounded=True,color=VIOLET,texte="Theme")
    #tx = SimpleTexteInput(cl,(300,150),200,backgroundText="hello",nb_char=10,bannedChar=["space"],taille=30)
    while ouvert:
        clock.tick(60) # 60 images par secondes (fluide)
        # si on a l'évenement QUIT
        
        
        if event.get(eventtype=QUIT):
            ouvert = False
        if not pause:
            if event.get(eventtype=MOUSEBUTTONUP):
                position = mouse.get_pos()
                print(f'>>> *clic* {position}')
                interactions.interact(position)
            if event.get(eventtype=KEYDOWN):
                presed = key.get_pressed()
                for k in cl.commands:
                    try:
                        code = key.key_code(k)
                    except Exception as ex:
                        continue
                    else:
                        if presed[code]:
                            cl.interact(code,False)
        fenetre.fill(couleur)
        
        if bg is not None:
            bg.draw(fenetre)

        #tx.affiche()
        sudok.affiche()
        """ Cadrillage d'interactions
        for i in range(10):
            draw.line(window,NOIR,((X//10)*i,0),((X//10)*i,Y))
        for i in range(10):
            draw.line(window,NOIR,(0,(Y//10)*i),(X,(Y//10)*i))
        """
        modeBt.affiche()
        # mise à jour de la fenetre
        display.flip()

    # ferme la fenetre
    quit()

main()
