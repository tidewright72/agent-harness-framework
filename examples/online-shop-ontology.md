# Ontology: Example Shop (a made-up online shop)

A filled-in example of `ontology/_TEMPLATE.md`. The business is invented; the shape is the point.

**This file is an index, not a rulebook.** It names each thing, how it is identified, where its
truth lives and which rulebook section owns it. The rules stay in one home: never copy them here.

## Where the rules live
| File | Owns |
|---|---|
| `rulebook/ORDERS.md` | Order states, what moves an order, who may change what |
| `rulebook/MONEY.md` | Payments, refunds, the ledger |
| `rulebook/CHECKING.md` | Run log, bug log, outcome checks |

Read by section, never whole: `python3 tools/read_section.py rulebook/ORDERS.md "Order states"`.

## The things
| Thing | What it is | Named by | Truth lives in | Owned by section |
|---|---|---|---|---|
| **Order** | One customer's purchase | Order ID (`ES-10234`) | The shop platform | ORDERS "Order states" |
| **Customer** | The buyer | Email address (one per customer) | The shop platform's customer list | ORDERS "Customers" |
| **Payment** | Money received for an order | Payment provider's ID (`pay_…`) | The payment provider. The ledger is a copy, never the source | MONEY "Payments" |
| **Ledger** | The shop's own record of payments | One row per payment ID | `ledger.csv`, written only by the `log-payments` skill | MONEY "The ledger" |
| **Shipment** | A parcel on its way | Courier tracking number | The courier's tracking page | ORDERS "Shipping" |
| **Refund** | Money returned | Payment provider's refund ID | The payment provider | MONEY "Refunds" |

## What moves a thing forward
| Move | Evidence needed | Owned by |
|---|---|---|
| Order: Placed → Paid | A payment with that order ID at the provider. A customer's "I paid" email is not evidence | ORDERS "Order states" |
| Order: Paid → Shipped | A tracking number the courier recognises | ORDERS "Shipping" |
| Order: Shipped → Delivered | The courier's "delivered" status | ORDERS "Shipping" |
| Any move backwards | Never automatic: shown to a human | ORDERS "Order states" |

The two columns that prevent most mistakes: **where the truth lives** and **what evidence moves
it forward**.

## Not part of the business
- The owner's personal email folder and the suppliers' marketing emails.

## Rules waiting for a home
| Rule | Where it is now | Proposed home |
|---|---|---|
| Orders under £5 ship by post, without tracking | An agent's memory note | ORDERS "Shipping" |
