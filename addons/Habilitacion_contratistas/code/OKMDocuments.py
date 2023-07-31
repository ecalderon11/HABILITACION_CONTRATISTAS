import requests
import logging
from requests.auth import HTTPBasicAuth


class OkmDocument(object):

    def __init__(self, username, password, url):
        self.auth = HTTPBasicAuth(username, password)
        self.url = url.__add__('/services/rest')
        self.folder_path = '/okm:root/Habilitacion Contratistas/'

    # We are able to upload a document to our system taking the path where it is locally.
    # The information returned includes the id of the document in the manager.
    def uploadDocument(self, srcPath, dst_path, dstName):
        request = self.url.__add__('/document/createSimple')
        r = requests.post(request,
                          files=(
                              ('content', open(srcPath, 'rb')),
                              ('docPath', dst_path + dstName  )
                              ),
                          auth=self.auth,
                          headers={'Accept': 'application/json; charset=utf-8'})
        if( r.status_code == 200):
            return str(r.json()['uuid'])
        

    # We obtain the document selected in the source path and we save it with the destination name.
    def getDocument(self, uuid_file, dstName):
        payload = {'docId': uuid_file}
        request = self.url.__add__('/document/getContent')
        r = requests.get(request, params=payload, auth=self.auth)
        tmp_folder = '/mnt/extra-addons/Habilitacion_contratistas/static/tmp/'
        with open(tmp_folder.__add__(dstName), 'wb') as file:
            file.write(r.content)
        assert r.status_code == 200

    # We get Children
    def getChildren(self, srcPath, type):
        payload = {'fldId': srcPath}
        request = self.url.__add__('/'+str(type)+'/getChildren')
        r = requests.get(request, params=payload,
                         auth=self.auth,
                         headers={'Accept': 'application/json; charset=utf-8'})
        with open(''.__add__('children.json'), 'w') as file:
            file.write(r.text)
        assert r.status_code == 200

    # We get a JSON with the version history of a concrete document, the JSON is saved in a file.
    def getDocumentVersionHistory(self, srcPath):
        payload = {'docId': srcPath}
        request = self.url.__add__('/document/getVersionHistory')
        r = requests.get(request, params=payload,
                         auth=self.auth,
                         headers={'Accept': 'application/json; charset=utf-8'})
        with open(''.__add__('versionHistory.json'), 'w') as file:
            file.write(r.text)
        assert r.status_code == 200

    # We get the properties of a document and we save them into a JSON.
    def getDocumentProperties(self, srcPath):
        payload = {'docId': srcPath}
        request = self.url.__add__('/document/getProperties')
        r = requests.get(request, params=payload,
                         auth=self.auth,
                         headers={'Accept': 'application/json; charset=utf-8'})
        with open(''.__add__('properties.json'), 'w') as file:
            file.write(r.text)
        assert r.status_code == 200

    # We copy a document to another new path.
    def copyDocument(self, srcPath, dstPath):
        payload = {'docId': srcPath, 'dstId': dstPath}
        request = self.url.__add__('/document/copy')
        r = requests.put(request, params=payload,
                         auth=self.auth)
        assert r.status_code == 204

    # We delete a document of a concrete path.
    def deleteDocument(self, srcPath):
        payload = {'docId': srcPath}
        request = self.url.__add__('/document/delete')
        r = requests.delete(request, params=payload, auth=self.auth)
        assert r.status_code == 204

    # We move a document from a sourcePath to another one.
    def moveDocument(self, srcPath, dstPath):
        self.copyDocument(srcPath, dstPath)
        self.deleteDocument(srcPath)

    
   
    def createFolder(self, name_folder):
        payload = {'path': self.folder_path.__add__(name_folder)}
        request = self.url.__add__('/folder/create')
        r = requests.post(request,
                          json= payload,
                          auth=self.auth,
                          headers={'Accept': 'application/json; charset=utf-8'}
                          )
        if r.status_code == 200:
            return str(r.json()['path'] + "/")
        return r
    
    def create_new_folder_request( self, year, month, day, id_request):
        return "a"
        self.createFolder( str(year) ) #Folder para el year
        self.createFolder( str(year) + "/" + str(month) ) #Para el mes
        self.createFolder( str(year) + "/" + str(month) + "/" + str(day) ) #Para el mes
        path_folder = self.createFolder( str(year) + "/" + str(month) + "/" + str(day) + "/" + str(id_request) ) #Para la solicitud
        return path_folder
        
    
#document_api = OkmDocument('okmAdmin', 'admin', 'http://localhost:8080/OpenKM')

#path_folder = document_api.create_new_folder_request( 2023, 10, 11, 3741045062004 )
#print( path_folder)
#print( type(path_folder))

#Subir un documento
#uuid_file = document_api.uploadDocument( '/home/milosagasdc11/hola.txt', path_folder , 'AA.txt' )
#print( type(uuid_file) )
#obtener documento
#document_api.getDocument( '897409c5-43c1-42db-828c-0236af45aef0', 'DocumentoExtraido.txt' )