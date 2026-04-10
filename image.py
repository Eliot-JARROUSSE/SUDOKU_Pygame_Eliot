import os
try:
    from pygame import *
except:
    os.system("python -m pip install pygame")
    from pygame import *
try:
    from PIL import Image as Img
except:
    os.system("python -m pip install pillow")
    from PIL import Image as Img

class Image(sprite.AbstractGroup):
    """Classe de gestion de sprite

    Gestion de la base de donnée :
        * fichier_principal : /Sprites
        * sous-fichiers :
            L'ensemble des sous fichiers sont concidéré comme un ensemble de
            sprites différents, le nom du sous fichier auquel la classe
            s'intéresse est indiqué dans l'initialisation.
        * modes :
            Les modes sont des fichiers à l'interieur des sous-fichiers, ils
            contiennent une ou plusieurs images si le sprite est animé.
        * animation :
            Les modes "animé" sont des modes qui contiennent plusieurs
            images, trié dans l'odre alphabétique, on choisi si le sprite 
            est animé lorsqu'on l'ajoute à la classe.
        * not-found :
            Si le mode entré n'existe pas, l'image est alors l'image d'erreur "not-found"
    """


    def __init__(self,im) -> None:
        """Initialisation de la classe

        Args:
            im (str): nom du fichier sprite
        """
        super().__init__()
        self.time = 0
        self.animated = {}
        self.modes = {}
        self.spritesById = {}
        for file in os.scandir("./Sprites/"+im): # pour chacuns des fichier du sous-fichier
            if file.is_file(): # si le fichier n'est pas un dossier
                gif_img = Img.open(file.path)
                default = self.modes.get("default",[])
                if not getattr(gif_img, "is_animated", False):
                    default.append(image.load(file.path))
                    self.modes["default"] = default # l'image est rangé dans le mode "default"
                else: # /!\ il est fortement déconseillé de mettre plus d'un fichier dans un mode contenant une image animé
                    for i in range(gif_img.n_frames):
                        gif_img.seek(i)
                        img = gif_img.convert('RGBA')
                        default.append(image.fromstring(img.tobytes("raw","RGBA"),img.size,"RGBA"))
                    self.modes["default"] = default # l'image est rangé dans le mode au nom du fichier
            else:              # si le fichier est un dossier
                for fl in os.scandir(file.path): # pour chaque fichiers du mode
                    if fl.is_file(): # si l'image est un fichier
                        gif_img = Img.open(fl.path)
                        if not getattr(gif_img, "is_animated", False):
                            default = self.modes.get(file.name,[])
                            default.append((fl.name,image.load(fl.path)))
                            self.modes[file.name] = default # l'image est rangé dans le mode au nom du fichier
                        else: # /!\ il est fortement déconseillé de mettre plus d'un fichier dans un mode contenant une image animé
                            default = self.modes.get(file.name,[])
                            for i in range(gif_img.n_frames):
                                img = gif_img.seek(i).convert('RGBA')
                                default.append((str(i),image.fromstring(img.tobytes("raw","RGBA"),img.size,"RGBA")))
                            self.modes[file.name] = default # l'image est rangé dans le mode au nom du fichier
                self.modes[file.name] = list(map(lambda x: x[1],sorted(self.modes.get(file.name,[]))))
                # la liste d'image du mode est rangé dans l'ordre croissant
        self.default = [image.load("./Sprites/notfound.png")]
        # image par défaut


    def add(self, x, y, mode, animated, delay = 60, id = None) -> None:
        """ajouter un sprite au groupe

        Args:
            x (int): abscisse du point en haut à droite du sprite
            y (int): ordonée du point en haut à droite du sprite
            mode (str): le mode du sprite
            animated (bool): si le sprite seras animé
            delay (int, optional): la fréquence d'animation. Defaults to 60.
            id (any, optional): custom id du sprite. Defaults to None.

        Raises:
            KeyError: si l'id n'est pas unique
        """
        sp = sprite.Sprite() # crée un sprite
        sp.image = self.modes.get(mode,self.default)[0] # l'image est mis à la première image du sprite
        if not mode in self.modes:
            mode = "notfound"
        rect = sp.image.get_rect()
        rect.topleft = (x,y) # positionnement du sprite
        sp.rect = rect
        # on gere l'id du sprite
        if not isinstance(id,str):
            if not len(list(filter(lambda x: x.isdecimal(),self.spritesById.keys()))): 
                # si il n'y pas déjà de sprites (non numériques)
                id = "1"
            else: # sinon on ajoute 1 par rapport au "plus grand" id
                id = str(max(map(int,filter(lambda x: x.isdecimal(),self.spritesById.keys())))+1)
        if id in self.spritesById:
            raise KeyError('la cle precise existe deja')
        
        self.spritesById[id] = (sp,mode,None)
        if animated: # si le sprite est animé
            self.animated[id] = (self.time+delay, delay, 0)
        return super().add(sp) # ajoute le sprite au groupe
    

    def remove(self, *id) -> None:
        """retire le sprite avec son id si pas d'id donné la classe est "reset"
        """
        if not len(id): # reset de la classe
            for i in self.spritesById.values():
                super().remove(i[0])
            self.spritesById = {}
            self.animated = {}
        else:
            for i in id: # pour chacuns des id donnée
                if i in self.spritesById: # si l'id existe
                    super().remove(self.spritesById[i][0])
                    del self.spritesById[i]
                    if i in self.animated: # si le sprite est animé
                        del self.animated[i]
    

    def moove(self, id, x, y, rep = 1):
        """attend l'implémentation de la classe trajet (qui viendras pas tout de suite)

        Args:
            id (_type_): _description_
            x (_type_): _description_
            y (_type_): _description_
            rep (int, optional): _description_. Defaults to 1.
        """
        pass
    

    def draw(self, surface: Surface) -> list[Rect]:
        """dessine l'ensemble des sprites

        Args:
            surface (Surface): la fenetre su laquelle dessiner les sprites

        Returns:
            list[Rect]: l'ensemble des rect des sprites
        """
        self.time += 1 # pose probleme /!\ 
        for k, (future,delais,im) in self.animated.items(): # pour chacuns des sprites animé
            if self.time > future: # si le temps a dépassé la prédiction
                sp,md,taille = self.spritesById[k]
                sp.image = self.modes.get(md,self.default)[im]
                # la position de l'animation est indiqué par im
                if taille is not None:
                    self.resize(taille,k)
                self.animated[k] = (self.time+delais, delais, (im+1)%len( self.modes.get(md,self.default) ))
                # la prédiction est le temps présent plus le délais
                # im augmente de 1 jusquà arrivé au nombre total d'animation, où il repart à 0
        return super().draw(surface) # le sprite est ajouté au groupe

    
    def resize(self,x,id=None):
        """change les proportion des sprites

        Args:
            x (int): nouvelle longeur du sprite
            id (str, optional): id du sprite à changer si l'id n'existe pas, tous les sprites sont changé. Defaults to None.
        
        /!\ resiste à l'animation mais pas au changement de mode /!\ 
        """
        if id in self.spritesById: # si l'id existe
            sp,mode,taille = self.spritesById[id]
            size = sp.rect.size
            size = x, size[1]*x//size[0]     # modification de la largeur à partir du raport d'agrandissement
            self.spritesById[id] = (sp,mode,x)
            sp.image = transform.scale(sp.image,size)
        else:                      # si l'id n'existe pas
            for ident in self.spritesById: # modification pour tous les sprites
                sp,mode,taille = self.spritesById[ident]
                size = sp.rect.size
                size = x, size[1]*x//size[0] # modification de la largeur à partir du raport d'agrandissement
                self.spritesById[ident] = (sp,mode,x)
                sp.image = transform.scale(sp.image,size)
    

    def changeMode(self,mode,id=None):
        """change le mode d'un sprite

        Args:
            mode (str): nouveau mode
            id (str, optional): id du sprite à changer si l'id n'existe pas, tous les sprites sont changé. Defaults to None.
        """
        if id in self.spritesById: # si l'id existe
            sp = self.spritesById[id][0]
            sp.image = self.modes.get(mode,self.default)[0]     # changement de l'image du sprite
            if not mode in self.modes:
                mode = "notfound"
            self.spritesById[id] = (sp,mode,None)
        else:                      # si l'id n'existe pas
            for sp in self.spritedict.keys(): # modification pour tous les sprites
                sp.image = self.modes.get(mode,self.default)[0] # changement de l'image du sprite
                if not mode in self.modes:
                    mode = "notfound"
                self.spritesById[id] = (sp,mode,None)