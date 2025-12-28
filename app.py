from flask import Flask,render_template,request,redirect,url_for
from pymongo import MongoClient
from bson.objectid import ObjectId
from dotenv import load_dotenv
import os
import cloudinary
import cloudinary.uploader

#load environment variables
load_dotenv()

app=Flask(__name__)

#MongoDB Connection
client=MongoClient(os.getenv("MONGO_URI"))
db=client["gallerydb"]
images=db["gallery"]

#Cloudinary Config
cloudinary.config(
  cloud_name=os.getenv("CLOUD_NAME"),
  api_key=os.getenv("CLOUD_API_KEY"),
  api_secret=os.getenv("CLOUD_API_SECRET"),
  secure=True
  )


#home
@app.route("/")
def index():
  return render_template("index.html")

#Image Upload Route
@app.route("/upload", methods=["GET","POST"])
def upload():
    if request.method == "POST":

        if "image" not in request.files:
            return "Error: No image field in form"

        file = request.files["image"]
        if file.filename == "":
            return "Error: No file selected"

        # Cloud Upload
        upload_result = cloudinary.uploader.upload(file)
        image_url = upload_result.get("secure_url", None)

        if not image_url:
            return "Cloudinary upload failed"

        images.insert_one({
            "name": request.form.get("name"),
            "description": request.form.get("description"),
            "url": image_url
        })

        return redirect(url_for("gallery"))

    return render_template("upload.html")



#Gallery Page
@app.route("/gallery")
def gallery():
    try:
        data = list(images.find())
        return render_template("gallery.html", images=data)
    except Exception as e:
        return f"Error in gallery: {e}"


#Delte Images
@app.route("/delete/<id>")
def delete(id):
  images.delete_one({"_id":ObjectId(id)})
  return redirect(url_for("gallery"))

@app.route("/update/<id>", methods=["GET","POST"])
def update(id):
    img = images.find_one({"_id": ObjectId(id)})

    if request.method == "POST":

        name = request.form.get("name")
        description = request.form.get("description")
        file = request.files.get("image")

        update_data = {"name": name, "description": description}

        # If new image uploaded → replace old image
        if file and file.filename != "":
            result = cloudinary.uploader.upload(file)
            new_url = result["secure_url"]
            update_data["url"] = new_url

        images.update_one(
            {"_id": ObjectId(id)},
            {"$set": update_data}
        )
        return redirect(url_for("gallery"))

    return render_template("update.html", img=img)


if __name__=="__main__":
  app.run(debug=True)