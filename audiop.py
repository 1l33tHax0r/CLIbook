import vlc 
import time
import json
import sys
import pathlib as pf
#init - > read files


"""

"""
acceptedformats=["*.json","*.mp3","*.mp4"]


keeper = "bookkeeper.json"

###


def json_manager(jcheck):
    
    #checks if JSON exists
    files={}

    
   
    if jcheck == False:
                #If doesnt exist, create a JSON file, close it, and set to True
                with open(keeper, "x", encoding="utf-8") as k:
                       jcheck=True
                       json.dump({"Selected": False}, k ,indent= 4)
    return jcheck
                
    


def sorter():

    
    global json_exists
    json_exists = False
    empty_json=True
    p=pf.Path(".")
    for format in acceptedformats:
        
        for f in p.glob(format):
            add_to_list_flag = True
            
            
            if not f.is_file():
                print(f)
                continue
            
            if keeper in f.name and not json_exists:
                json_exists=True
                add_to_list_flag = False

            else:
                  json_exists=json_manager(json_exists)
                  
            

            if add_to_list_flag == True:
                check_file.add(f.name)


    return (json_exists)



def present_checker(S):
    #checks if all books are loaded
     with open(keeper, "r+", encoding="utf-8") as k:
          data = json.load(k)
       

          if len(data) == 0:
               
               for f in S:
                    
                    data[f] = "NULLTIME"
          
          
          else:
            keyv = set(data.keys())
            for f in S:
                if f in keyv:
                    
                    continue
                else:
                     print(f"Adding {f}...")
                     data[f] = "NULLTIME"

          print(data)
          k.seek(0)
          k.truncate()

          json.dump(data, k, indent=4)
          
def selector():
    #selects a book
    with open(keeper, "r+", encoding="utf-8") as k:
        data = json.load(k)
        
        lock = data.get("Selected") 
        
 
        c=1
        print("-"*15)
        print("Q. Exit")
        if not lock:
            keys=list(data.keys())
            keys.pop(0)
            for i in keys:
                print(f"{c}. {i}")
                c +=1
            print("-"*15)
            
            while True:
                try:
                    selected = input("Select a book number: ")
                    
                    if selected in "Q":
                        print(selected)
                        return None
                    else:
                        selected=int(selected)
                        if type(selected)==int:
                            YN = int(input(f"Are you sure you want to read {keys[selected-1]} ?\nWrite 1 for Yes and 2 for no: "))
                            if YN==1:
                                break
                except ValueError:
                     print("Enter a number")
                except IndexError:
                     print("Book not in list. Select a valid index.")
                except:
                     print("Something undefined happened")
            
            
            lock = selected
            return lock        
        else:
             
             return lock





def json_locker(n ):
     
    with open(keeper, "r+", encoding='utf-8') as k:
        data = json.load(k)
        key_lock_checker = data.get('Selected')
        if key_lock_checker == n:
            return True
        
        else:
             
            del data['Selected']
            newdata = {'Selected': n}
            print(data)
            newdata = newdata | data
        
        k.seek(0)
        k.truncate()

        json.dump(newdata, k, indent=4)

        return True

def speed_selector(b):
    """Simply asks for speed. VLC handles the rest, so no need to export new files!"""
    try:
        speed = input("Please select a playback speed (e.g., 1.0, 1.5, 2.0): ")
        if "Q" in speed.upper():
            sys.exit()
            return "EXITCODE"
        return float(speed)
    except ValueError:
        print("Invalid input. Defaulting to 1.0x")
        return 1.0


def player(n, isemergency, speed_factor):
    global running
    
    with open(keeper, "r", encoding='utf-8') as k:
        data = json.load(k)
    
    # Get the filename (assuming n is the index and keys[0] is 'Selected')
    keys = list(data.keys())
    music_file = keys[n] 
    timestamp = data.get(music_file, 0)
    print(timestamp)

    if timestamp == "NULLTIME":
        timestamp = 0
    
    # Initialize VLC Instance
    instance = vlc.Instance('--quiet')
    player = instance.media_player_new()
    media = instance.media_new(music_file)
    player.set_media(media)

    # Start playback
    player.play()
    
    # VLC needs a tiny moment to load the file before setting time/speed
    time.sleep(0.1) 
    
    # SET SPEED AND START POSITION
    player.set_rate(speed_factor)
    player.set_time(int(float(timestamp) * 1000)) # VLC uses milliseconds

    running = True
    print(f"\nNow playing: {music_file} at {speed_factor}x speed")
    print("[P]ause | [C]ontinue | [S]top")

    while True:

        if player.get_state() == vlc.State.Ended:
            print("\n--- Book Finished! ---")
            with open(keeper, "r", encoding='utf-8') as k:
                data = json.load(k)
            data['Selected'] = False # Reset progress

            data[music_file] = "NULLTIME" # Reset progress
            
            with open(keeper, "w", encoding='utf-8') as k:
                json.dump(data, k, indent=4)
            return None # Exit the player function
        
        if not isemergency:
            inp = input(">> ").upper().strip()
        else:
            inp = "S"

        if inp == "P":
            player.pause() # VLC pause() toggles, but we can be explicit
            running = False
            print("Paused.")

        elif inp == "C":
            player.play()
            running = True
            print("Resumed.")

        elif inp == "S":
            # Get current time in seconds (VLC returns ms)
            current_pos = player.get_time() / 1000.0
            player.stop()

            # Save to JSON
            with open(keeper, "r", encoding='utf-8') as k:
                data = json.load(k)
            
            # If near the end (within 2 seconds), reset to NULLTIME
            duration = player.get_length() / 1000.0
            if duration > 0 and (duration - current_pos) < 2:
                data[music_file] = "NULLTIME"
                print("Finished! Book reset.")
                data["Selected"] = False
            else:
                data[music_file] = current_pos
                print(f"Saved at {current_pos:.2f}s")

            with open(keeper, "w", encoding='utf-8') as k:
                json.dump(data, k, indent=4)
            
            return None
                       

                
                
                
                
            



def main():
    while True:
        try:
                print("CWD:", pf.Path.cwd())
                global book_number
                global check_file
                check_file=set()
                    

                    #JSON EXISTS je
                    
              
                je = sorter()

             

                if len(check_file)==0:
                     print("WARNING: NO BOOKS FOUND. PLEASE LAUNCH AGAIN")
                        

                present_checker(check_file)

                book_number = selector()
                print(book_number)
                if book_number is None:
                    sys.exit()

                json_locker(book_number)
                speed=speed_selector(book_number)
                book_number = player(book_number, False,speed)
                
                
        except KeyboardInterrupt:
            print("CAUGHT!!!")
            def emergencysave():

                player(book_number, True,1)
                return 0
            emergencysave()
            sys.exit()
            return 0
    

main()