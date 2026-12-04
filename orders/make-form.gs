// Builds the Memory Lane order form and connects it to the order sheet.
// Paste into script.google.com (New project), press Run, and allow it once.
function buildMemoryLaneForm() {
  var SHEET_ID = '1013jackpXoD8uw4UYX_VdfYuMp7A8J-nFw3STj1Q1GM'; // "Memory Lane Order (Responses)" in Memory Lane Orders
  var form = FormApp.create('Memory Lane Order');
  form.setDescription('Thank you for your order! Fill this in and upload your photos on the next page.\n\n' +
    'Photo tips: clear photos of people, pets, homes and favorite places work best. Phone photos are fine, iPhone photos too. ' +
    'Please skip photos with famous cartoon characters, logos or team gear: they can\'t be drawn.\n\n' +
    'You\'ll get a proof to look over within 1 to 3 days. Your photos are used only for your book and deleted 30 days after delivery.');
  try { form.setEmailCollectionType(FormApp.EmailCollectionType.VERIFIED); } catch (e) { form.setCollectEmail(true); }
  form.setConfirmationMessage('Thank you! Your photos are on their way to us. Your proof arrives by email within 1 to 3 days.');

  form.addTextItem().setTitle('Name used at checkout').setRequired(true);
  form.addMultipleChoiceItem().setTitle('Format').setChoiceValues(['Printable PDF', 'Printed book']).setRequired(true);
  form.addTextItem().setTitle('Who is the book for? (printed on the cover as "For ...")').setRequired(true);
  form.addTextItem().setTitle('Who is it from? (printed as "With love from ...")').setRequired(true);
  form.addTextItem().setTitle('Book title (leave blank for "Memories of Home")');
  form.addListItem().setTitle('Cover color').setChoiceValues(['Deep teal', 'Navy and gold', 'Plum', 'Sage green', 'Dusty blue', 'Rose', 'Warm cream']).setRequired(true);
  form.addListItem().setTitle('Language').setChoiceValues(['English', 'Spanish', 'French']).setRequired(true);
  form.addMultipleChoiceItem().setTitle('Marker-safe (blank backs, for markers)?').setChoiceValues(['Yes', 'No']).setRequired(true);
  form.addParagraphTextItem().setTitle('Names or notes for the photos (e.g. "photo 3: Grandpa\'s farm")');
  form.addParagraphTextItem().setTitle('Shipping address (printed books only)');
  form.addCheckboxItem().setTitle('I have the right to share these photos and agree to the privacy policy')
    .setChoiceValues(['I agree']).setRequired(true);
  form.addPageBreakItem().setTitle('Upload your photos').setHelpText('Put the photo you want on the cover first. Up to 10 photos in each box.');

  form.setDestination(FormApp.DestinationType.SPREADSHEET, SHEET_ID);
  SpreadsheetApp.flush();
  var ss = SpreadsheetApp.openById(SHEET_ID), tab = null;
  ss.getSheets().forEach(function (s) { if (s.getFormUrl()) tab = s; });
  if (tab) { var c = tab.getLastColumn(); tab.getRange(1, c + 1, 1, 3).setValues([['Status', 'Proof', 'Order ID']]); }

  Logger.log('DONE. Customer link (put this in Stripe): ' + form.getPublishedUrl());
  Logger.log('Edit link (to add the photo boxes): ' + form.getEditUrl());
}
