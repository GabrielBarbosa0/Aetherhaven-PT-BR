package com.hexvane.aetherhaven.ptbr;

import com.hexvane.aetherhaven.villager.AetherhavenRoleLabels;
import java.util.Locale;

/** Rótulos de profissões que a interface de diálogo não envia ao sistema de idiomas. */
public final class PtBrRoleLabels {
    private PtBrRoleLabels() {
    }

    public static String professionTranslationKey(String roleId, String kind) {
        return AetherhavenRoleLabels.professionTranslationKey(roleId, kind);
    }

    public static String kindDisplayTitle(String kind) {
        if (kind == null || kind.isBlank()) {
            return "Residente";
        }

        return switch (kind.trim().toLowerCase(Locale.ROOT)) {
            case "elder" -> "Ancião";
            case "innkeeper" -> "Estalajadeiro";
            case "merchant" -> "Comerciante";
            case "farmer" -> "Agricultor";
            case "blacksmith" -> "Ferreiro";
            case "priestess" -> "Sacerdotisa";
            case "miner" -> "Mineiro";
            case "logger" -> "Lenhador";
            case "rancher" -> "Pecuarista";
            case "guild_master" -> "Mestre da Guilda";
            case "crystal_keeper" -> "Guardião dos Cristais";
            case "pyrotechnic" -> "Pirotécnico";
            case "florist" -> "Florista";
            case "builder" -> "Construtor";
            case "bard" -> "Bardo";
            case "townsfolk" -> "Morador";
            case "alchemist" -> "Alquimista";
            case "chef" -> "Cozinheiro";
            case "clown" -> "Palhaço";
            case "crafter" -> "Artesão";
            case "curator" -> "Curador";
            case "doctor" -> "Médico";
            case "druid" -> "Druida";
            case "furniture_merchant" -> "Comerciante de Móveis";
            case "leatherworker" -> "Coureiro";
            case "monster_hunter" -> "Caçador de Monstros";
            case "stablemaster" -> "Mestre do Estábulo";
            case "warehouse_manager" -> "Gerente do Armazém";
            case "guard" -> "Guarda";
            case "adventurer", "guild_adventurer" -> "Aventureiro";
            case "visitor", "wanderer" -> "Visitante";
            default -> AetherhavenRoleLabels.kindDisplayTitle(kind);
        };
    }
}
