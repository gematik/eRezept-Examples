RuleSet: StructuredDosage(renderedDosageInstruction)
* extension[+].url = "http://hl7.org/fhir/5.0/StructureDefinition/extension-MedicationDispense.renderedDosageInstruction"
* extension[=].valueMarkdown = {renderedDosageInstruction}
* extension[+]
  * url = "http://ig.fhir.de/igs/medication/StructureDefinition/GeneratedDosageInstructionsMeta"
  * extension[+]
    * url = "algorithmVersion"
    * valueString = "1.0.1"
  * extension[+]
    * url = "language"
    * valueCode = #de-DE

RuleSet: StructuredDosage-1-0-1-0
* dosageInstruction.timing.repeat
  * frequency = 2
  * period = 1
  * periodUnit = #d
  * when[+] = #MORN
  * when[+] = #EVE

* dosageInstruction.doseAndRate.doseQuantity
  * value = 1
  * unit = "Stück"
  * system = "https://fhir.kbv.de/CodeSystem/KBV_CS_SFHIR_BMP_DOSIEREINHEIT"
  * code = #1