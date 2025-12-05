import random
import smtplib
import os
from email.mime.text import MIMEText
from email.utils import formataddr # ADD THIS IMPORT

# --- 1. CONFIGURATION ---
# Replace these with your family's names and emails
# The format should be: "Name": "email@example.com"
FAMILY_MEMBERS = {
    "Leticia Oliveira": "Leleaure@hotmail.com",
    "Vinicius Oliveira": "Viaure98@hotmail.com",
    "Gabriel Shoga": "shogagabriel@gmail.com",
    "Lurdes Shoga": "Lurdes.shoga@hotmail.com",
    "Cleusa Oliveira": "bazarmarinez@hotmail.com",
    "Adriana Sucasas": "adrianaudesign@hotmail.com",
    "Valcir Oliveira": "oliveira.valcir@hotmail.com",
    "Sydão Sucasas": "stsudesign@hotmail.com",
    "Gael Shoga": "gaelshoga@gmail.com",
    "Pietro Shoga": "pietroshoga@gmail.com",
    "Ana Shoga": "anashoga@hotmail.com",
    "Edinaldo Junior": "juniorjr_@hotmail.com",
    "Sydney Nego": "sydney.ribeiro.sucasas@gmail.com",
    "Solange Shoga": "solangesucasas@gmail.com",
    "Leonardo Cintra": "Leonardo.1999@hotmail.com",
    "Toshio Junior": "edsonshoga@gmail.com",
    "Julia Sucasas": "juliasucasas@gmail.com",
    "Cris Shoga": "cristianeshoga@hotmail.com",
    "Gabriel Ribeiro": "gabriel376@hotmail.com",
    "Heleni Ribeiro": "fabianri1968@gmail.com"
}

# Your email account details (must be a Gmail account for this configuration)
# 🚨 IMPORTANT: You must generate an 'App Password' for your Gmail account.
# See instructions below.
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587  # Standard port for TLS encryption
SENDER_EMAIL = "edsonshoga@gmail.com"  # e.g., 'familyorganizer@gmail.com'
SENDER_PASSWORD = "cuca chzi gegl kkho"  # 🚨 Your generated App Password, NOT your main account password

# NEW: The display name you want recipients to see
SENDER_DISPLAY_NAME = "Amigo Secreto🎅"

# Secret Santa Rules
GIFT_BUDGET = "$50"
EXCHANGE_DATE = "December 24th"

# --- 2. ASSIGNMENT LOGIC ---
def generate_assignments(members):
    """
    Creates a Secret Santa assignment that guarantees a single, continuous cycle 
    with maximum randomness and zero sub-cycles.
    """
    givers = list(members.keys())
    
    # 1. Start the cycle with a random person
    start_person = random.choice(givers)
    current_giver = start_person
    
    # 2. Keep track of who has been assigned as a RECEIVER
    # This prevents anyone from being assigned more than once (or not at all)
    unassigned_receivers = set(givers)
    assignments = {}
    
    # The loop runs N-1 times (19 times for 20 people)
    # The final 20th assignment is handled outside the loop to close the cycle
    
    # We remove the starting person from the potential receiver list immediately
    # to ensure they are the *very last* person to receive a gift (from the last giver)
    unassigned_receivers.remove(start_person)

    # N-1 Assignments (19 assignments)
    for _ in range(len(givers) - 1):
        
        # Determine the possible receivers for the current giver
        # Rule 1: The giver cannot draw themselves.
        # Rule 2: The giver cannot draw the person who currently holds the 'current_giver' slot (i.e., the person who just gave). 
        #         (This check is redundant since we remove the start_person early and handle the final cycle close).
        
        possible_receivers = list(unassigned_receivers - {current_giver})
        
        # CRITICAL CHECK for the second-to-last assignment (prevents a forced sub-cycle)
        # If the set of possible receivers is only the final two people, 
        # and one of them is the starting person, we must force the assignment 
        # to ensure the single cycle is completed.
        if len(possible_receivers) == 1:
             # This should ideally never happen with the current logic flow, 
             # but we keep the logic simple by ensuring 'unassigned_receivers' always leads 
             # to the starting person last.
             pass 

        # 3. Select a random receiver from the remaining pool
        # This is the "Random Jump" step
        if not possible_receivers:
            # Fallback for the last assignment if no one is left (shouldn't happen here)
            # This is where the last giver assigns to the starting person.
            receiver = start_person 
        else:
            # Select any random person from the available receivers
            receiver = random.choice(possible_receivers)
        
        # 4. Make the assignment and update the pools
        assignments[current_giver] = receiver
        unassigned_receivers.remove(receiver)
        current_giver = receiver # The receiver becomes the giver in the next step

    # 5. CLOSE THE CYCLE: The last person who gave (current_giver) MUST give to the starting person
    assignments[current_giver] = start_person
    
    print(f"✅ Generated single-cycle assignment using random jumps.")
    return assignments

# --- 3. EMAIL FUNCTION ---
def send_email(giver, receiver_name):
    """
    Sends the Secret Santa assignment email.
    """
    
    # Get the giver's email address
    receiver_email = FAMILY_MEMBERS[giver]

    # Create the email content
    subject = "🎅 Seu amigo secreto já foi sorteado!"
    body = f"""
    Ola {giver},

    Amigo secreto da nossa grande familia ja foi sorteado! 🎁

    Seu amigo é:
    *** {receiver_name} ***

    Isso é um segredo!
    Espero vocês no dia 24/12, no salão do prédio!
    Boas festas!
    """

    msg = MIMEText(body)
    msg['Subject'] = subject
    # 🌟 CRITICAL CHANGE HERE 🌟
    # This formats the header as: "The Secret Santa Elf 🎅 <your_email@gmail.com>"
    msg['From'] = formataddr((SENDER_DISPLAY_NAME, SENDER_EMAIL))
    msg['To'] = receiver_email

    # Send the email using the SMTP server
    try:
        # Connect to the server and start TLS encryption
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        
        # Log in to your email account
        server.login(SENDER_EMAIL, SENDER_PASSWORD)
        
        # Send the mail
        server.sendmail(SENDER_EMAIL, receiver_email, msg.as_string())
        server.quit()
        print(f"✅ Email successfully sent to {giver} ({receiver_email})")
        
    except Exception as e:
        print(f"❌ Failed to send email to {giver}. Error: {e}")
        print("Please check your SENDER_EMAIL, SENDER_PASSWORD (App Password), and ensure less secure app access is handled.")


# --- 4. MAIN EXECUTION ---
if __name__ == "__main__":
    if len(FAMILY_MEMBERS) != 20:
        print(f"⚠️ Warning: The script expects 20 members, but found {len(FAMILY_MEMBERS)}. Continuing with available members.")

    print("\n--- Generating Secret Santa Assignments ---")
    
    # Generate the assignments
    assignments = generate_assignments(FAMILY_MEMBERS)
    
    # Print assignments to the console (ONLY for testing/verification!)
    #print("\nAssignments (DO NOT SHARE):")
    #for giver, receiver in assignments.items():
    #    print(f"{giver} -> {receiver}")

    # Ask the user before sending
    confirmation = input("\nDo you want to send the assignments via email now? (y/n): ")

    if confirmation.lower() == 'y':
        print("\n--- Sending Emails ---")
        for giver, receiver in assignments.items():
            send_email(giver, receiver)
        print("\n--- Assignment process complete! ---")
    else:
        print("\nEmail sending cancelled. Assignments generated but not sent.")