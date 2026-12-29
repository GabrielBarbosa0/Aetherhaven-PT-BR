package com.hexvane.aetherhaven.ptbr;

import com.hexvane.aetherhaven.mastery.CoreVillagerMasteryService;
import com.hexvane.aetherhaven.town.TownRecord;

/** Localized adapter used only by the production-storage page. */
public final class PtBrProductionLabels {
    private PtBrProductionLabels() {
    }

    public static int level(TownRecord town, String kind) {
        return CoreVillagerMasteryService.level(town, kind);
    }

    public static String toolId(TownRecord town, String kind) {
        return localizeTool(CoreVillagerMasteryService.toolId(town, kind));
    }

    private static String localizeTool(String id) {
        if (id == null) {
            return null;
        }
        String family;
        String tier;
        if (id.startsWith("Tool_Pickaxe_")) {
            family = "Picareta";
            tier = id.substring("Tool_Pickaxe_".length());
        } else if (id.startsWith("Tool_Hatchet_")) {
            family = "Machado";
            tier = id.substring("Tool_Hatchet_".length());
        } else {
            return id.replace("Tool_", "").replace('_', ' ');
        }
        return family + switch (tier) {
            case "Crude" -> " Rústica";
            case "Copper" -> " de Cobre";
            case "Iron" -> " de Ferro";
            case "Thorium" -> " de Tório";
            case "Cobalt" -> " de Cobalto";
            case "Adamantite" -> " de Adamantita";
            case "Mithril" -> " de Mithril";
            default -> " " + tier.replace('_', ' ');
        };
    }
}
